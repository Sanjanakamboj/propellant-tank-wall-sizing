import pytest

from tankwall.full_shell_comparison import (
    BARREL_GEOMETRY,
    PRESSURE_REQ,
    TANK_GEOMETRY,
    build_comparison,
    check_dome_marginality,
    compute_composite_full_shell,
    compute_metallic_full_shell,
)
from tankwall.material_database import AL_2219_T87, TI_6AL_4V
from tankwall.composite import CARBON_EPOXY_UD
from tankwall.composite.dome_sizing import (
    DOME_MAX_TOTAL_PLIES,
    DOME_MIN_TOTAL_PLIES,
    evaluate_dome_candidate,
    generate_dome_candidates,
)


# --- Metallic regression (Session 3) ----------------------------------------


def test_al_full_shell_reproduces_session3_values():
    result = compute_metallic_full_shell(AL_2219_T87)
    assert result.barrel_mass == pytest.approx(47.7971, abs=1e-3)
    assert result.dome_mass == pytest.approx(15.9324, abs=1e-3)
    assert result.total_shell_mass == pytest.approx(63.7295, abs=1e-3)


def test_ti_full_shell_reproduces_session3_values():
    result = compute_metallic_full_shell(TI_6AL_4V)
    assert result.barrel_mass == pytest.approx(32.9619, abs=1e-3)
    assert result.dome_mass == pytest.approx(10.9873, abs=1e-3)
    assert result.total_shell_mass == pytest.approx(43.9492, abs=1e-3)


# --- Composite subsystem regression (Session 6 barrel, Session 8 dome) -----


def test_composite_barrel_winner_reproduces_session6_value():
    result = compute_composite_full_shell()
    assert result.barrel.ply_count == 32
    assert result.barrel.laminate_thickness == pytest.approx(0.004)
    assert result.barrel.barrel_mass == pytest.approx(30.1593, abs=1e-3)
    assert result.barrel.governing.failure_index == pytest.approx(0.8512, abs=1e-3)
    assert result.barrel.tsai_hill.failure_index == pytest.approx(0.8642, abs=1e-3)
    assert result.barrel.tsai_wu.failure_index == pytest.approx(0.7659, abs=1e-3)


def test_composite_dome_winner_reproduces_session8_value():
    result = compute_composite_full_shell()
    assert result.dome.analysis.ply_count == 22
    assert result.dome.analysis.laminate_thickness == pytest.approx(0.00275)
    assert result.dome.dome_mass == pytest.approx(13.8230, abs=1e-3)
    assert result.dome.analysis.max_stress.failure_index == pytest.approx(0.9552, abs=1e-3)
    assert result.dome.analysis.tsai_hill.failure_index == pytest.approx(0.9981, abs=1e-3)
    assert result.dome.analysis.tsai_wu.failure_index == pytest.approx(0.8216, abs=1e-3)


# --- Composite total mass ----------------------------------------------------


def test_composite_total_mass_is_barrel_plus_domes():
    result = compute_composite_full_shell()
    assert result.total_mass == pytest.approx(result.barrel.barrel_mass + result.dome.dome_mass)


def test_composite_barrel_and_dome_are_independently_sized():
    """The composite barrel and dome must NOT share a stacking sequence
    -- they are independently sized structural regions."""
    result = compute_composite_full_shell()
    assert result.barrel.stacking_sequence != result.dome.analysis.stacking_sequence
    assert result.barrel.ply_count != result.dome.analysis.ply_count


# --- Common geometry/pressure basis ------------------------------------------


def test_all_concepts_share_identical_geometry_and_pressure_basis():
    rows = build_comparison()
    # All rows must report the SAME internal volume (same geometry).
    volumes = {row.internal_volume for row in rows}
    assert len(volumes) == 1
    assert volumes.pop() == pytest.approx(TANK_GEOMETRY.internal_volume)

    assert BARREL_GEOMETRY.internal_radius == pytest.approx(0.5)
    assert BARREL_GEOMETRY.barrel_length == pytest.approx(1.5)
    assert PRESSURE_REQ.meop == pytest.approx(2.0e6)
    assert PRESSURE_REQ.burst_factor == pytest.approx(1.5)
    assert PRESSURE_REQ.burst_pressure == pytest.approx(3.0e6)


def test_metallic_and_composite_use_same_sizing_pressure():
    al = compute_metallic_full_shell(AL_2219_T87)
    ti = compute_metallic_full_shell(TI_6AL_4V)
    assert al.sizing_pressure == pytest.approx(PRESSURE_REQ.burst_pressure)
    assert ti.sizing_pressure == pytest.approx(PRESSURE_REQ.burst_pressure)


# --- Ranking is computed, not hard-coded -------------------------------------


def test_ranking_is_computed_from_actual_total_mass():
    rows = build_comparison()
    sorted_by_reported_relative = sorted(rows, key=lambda r: r.relative_mass_vs_lightest)
    sorted_by_actual_total_mass = sorted(rows, key=lambda r: r.total_mass)
    assert [r.concept_name for r in sorted_by_reported_relative] == [
        r.concept_name for r in sorted_by_actual_total_mass
    ]
    # The lightest concept must have relative_mass_vs_lightest == 0.
    lightest = sorted_by_reported_relative[0]
    assert lightest.relative_mass_vs_lightest == pytest.approx(0.0, abs=1e-9)


def test_lightest_concept_is_titanium_by_actual_computed_masses():
    """This is the ACTUAL computed result for this session's inputs --
    not assumed in advance."""
    rows = build_comparison()
    lightest = min(rows, key=lambda r: r.total_mass)
    assert lightest.concept_name == "Ti-6Al-4V"


# --- Mass fractions -----------------------------------------------------------


def test_mass_fractions_sum_to_one_for_all_concepts():
    rows = build_comparison()
    for row in rows:
        assert row.barrel_mass_fraction + row.dome_mass_fraction == pytest.approx(1.0)


def test_metallic_concepts_reproduce_geometric_75_25_split():
    rows = build_comparison()
    metallic_rows = [r for r in rows if r.metallic_result is not None]
    assert len(metallic_rows) == 2
    for row in metallic_rows:
        assert row.barrel_mass_fraction == pytest.approx(0.75, abs=1e-3)
        assert row.dome_mass_fraction == pytest.approx(0.25, abs=1e-3)


def test_composite_does_not_reproduce_the_metallic_75_25_split():
    rows = build_comparison()
    composite_row = next(r for r in rows if r.composite_result is not None)
    assert composite_row.barrel_mass_fraction != pytest.approx(0.75, abs=1e-2)


# --- Determinism ---------------------------------------------------------------


def test_build_comparison_is_deterministic():
    rows_a = build_comparison()
    rows_b = build_comparison()
    for a, b in zip(rows_a, rows_b):
        assert a.concept_name == b.concept_name
        assert a.total_mass == pytest.approx(b.total_mass)
        assert a.barrel_mass == pytest.approx(b.barrel_mass)
        assert a.dome_mass == pytest.approx(b.dome_mass)


# --- Dome marginality check ---------------------------------------------------


def test_dome_marginality_check_finds_a_next_heavier_feasible_candidate():
    composite = compute_composite_full_shell()
    dome_candidates = generate_dome_candidates(DOME_MIN_TOTAL_PLIES, DOME_MAX_TOTAL_PLIES)
    dome_results = [
        evaluate_dome_candidate(CARBON_EPOXY_UD, c, TANK_GEOMETRY.internal_radius, PRESSURE_REQ.burst_pressure)
        for c in dome_candidates
    ]
    check = check_dome_marginality(dome_results, composite.dome)

    assert check.selected.dome_mass == pytest.approx(composite.dome.dome_mass)
    assert check.next_heavier is not None
    assert check.next_heavier.dome_mass > check.selected.dome_mass
    assert check.next_heavier.is_multi_criterion_feasible


def test_dome_marginality_check_does_not_replace_the_selected_optimum():
    composite = compute_composite_full_shell()
    dome_candidates = generate_dome_candidates(DOME_MIN_TOTAL_PLIES, DOME_MAX_TOTAL_PLIES)
    dome_results = [
        evaluate_dome_candidate(CARBON_EPOXY_UD, c, TANK_GEOMETRY.internal_radius, PRESSURE_REQ.burst_pressure)
        for c in dome_candidates
    ]
    check = check_dome_marginality(dome_results, composite.dome)
    # The "selected" field must remain exactly the original winner.
    assert check.selected.composition == composite.dome.composition


def test_dome_marginality_check_returns_none_when_no_heavier_candidate_exists():
    """If every multi-criterion-feasible candidate is lighter than or
    equal to the selected one, report None rather than inventing one."""
    # Construct an artificial scenario: only the selected candidate itself.
    composite = compute_composite_full_shell()
    check = check_dome_marginality([composite.dome], composite.dome)
    assert check.next_heavier is None
