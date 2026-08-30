import numpy as np
import pytest

from tankwall.composite.dome_sizing import (
    DOME_MAX_TOTAL_PLIES,
    DOME_MIN_TOTAL_PLIES,
    DomeSizingResult,
    evaluate_dome_candidate,
    generate_dome_candidates,
    select_minimum_mass_multi_criterion_feasible_dome,
)
from tankwall.composite.barrel_sizing import ALLOWED_ANGLES_DEG, LaminateComposition, build_laminate
from tankwall.composite.dome_analysis import analyze_dome_laminate
from tankwall.composite.laminate import Laminate, Ply, extensional_matrix, solve_membrane_strain
from tankwall.composite.mass import idealized_dome_shell_mass
from tankwall.composite.material_database import CARBON_EPOXY_UD
from tankwall.composite.dome_resultants import circumferential_membrane_resultant, meridional_membrane_resultant

R, P = 0.5, 3.0e6


def _angle_counts(sequence):
    counts = {}
    for a in sequence:
        counts[a] = counts.get(a, 0) + 1
    return counts


def _all_results(min_plies=DOME_MIN_TOTAL_PLIES, max_plies=DOME_MAX_TOTAL_PLIES):
    candidates = generate_dome_candidates(min_plies, max_plies)
    return candidates, [evaluate_dome_candidate(CARBON_EPOXY_UD, c, R, P) for c in candidates]


# --- Candidate constraints ----------------------------------------------------


def test_all_dome_candidates_use_only_allowed_angles():
    candidates = generate_dome_candidates(8, 24)
    for c in candidates:
        laminate = build_laminate(CARBON_EPOXY_UD, c)
        for angle in laminate.stacking_sequence:
            assert angle in ALLOWED_ANGLES_DEG


def test_all_dome_candidates_are_symmetric():
    candidates = generate_dome_candidates(8, 24)
    for c in candidates:
        seq = build_laminate(CARBON_EPOXY_UD, c).stacking_sequence
        n = len(seq)
        for i in range(n // 2):
            assert seq[i] == seq[n - 1 - i]


def test_all_dome_candidates_are_balanced():
    candidates = generate_dome_candidates(8, 24)
    for c in candidates:
        seq = build_laminate(CARBON_EPOXY_UD, c).stacking_sequence
        counts = _angle_counts(seq)
        assert counts.get(45.0, 0) == counts.get(-45.0, 0)


def test_all_dome_candidates_within_ply_count_bounds():
    candidates = generate_dome_candidates(8, 24)
    for c in candidates:
        assert 8 <= c.total_ply_count <= 24
        assert c.total_ply_count % 2 == 0


# --- Determinism and duplicate elimination ------------------------------------


def test_dome_generation_is_deterministic():
    a = generate_dome_candidates(8, 24)
    b = generate_dome_candidates(8, 24)
    assert a == b


def test_no_duplicate_dome_compositions():
    candidates = generate_dome_candidates(8, 24)
    seen = set()
    for c in candidates:
        key = (c.half_n0, c.half_n45, c.half_n90)
        assert key not in seen
        seen.add(key)


# --- Composition/permutation equivalence (dome load, not assumed from barrel) --


def test_permutation_equivalence_holds_under_dome_load():
    """Two differently-ordered, equally symmetric/balanced laminates with
    the SAME composition must produce identical A, membrane strain, and
    ALL THREE governing FIs under the DOME (Nm=Nc) load -- verified
    explicitly here, not assumed from the barrel's Session 5 test."""
    seq_a = (0, 45, -45, 90, 90, -45, 45, 0)
    seq_b = (45, 0, -45, 90, 90, -45, 0, 45)
    assert sorted(seq_a) == sorted(seq_b)

    lam_a = Laminate(tuple(Ply(CARBON_EPOXY_UD, a) for a in seq_a))
    lam_b = Laminate(tuple(Ply(CARBON_EPOXY_UD, a) for a in seq_b))

    A_a = extensional_matrix(lam_a)
    A_b = extensional_matrix(lam_b)
    assert np.allclose(A_a, A_b)

    result_a = analyze_dome_laminate(lam_a, P, R)
    result_b = analyze_dome_laminate(lam_b, P, R)

    assert np.allclose(result_a.eps0, result_b.eps0)
    assert result_a.max_stress.failure_index == pytest.approx(result_b.max_stress.failure_index)
    assert result_a.tsai_hill.failure_index == pytest.approx(result_b.tsai_hill.failure_index)
    assert result_a.tsai_wu.failure_index == pytest.approx(result_b.tsai_wu.failure_index)


# --- Dome mass ----------------------------------------------------------------


def test_dome_mass_hand_calc():
    composition = LaminateComposition(half_n0=2, half_n45=0, half_n90=0)  # 4 plies, all 0deg
    laminate = build_laminate(CARBON_EPOXY_UD, composition)
    expected_thickness = 4 * CARBON_EPOXY_UD.ply_thickness
    import math
    expected_mass = CARBON_EPOXY_UD.density * (4.0 * math.pi * R ** 2) * expected_thickness
    assert idealized_dome_shell_mass(laminate, R) == pytest.approx(expected_mass)


def test_dome_mass_scales_linearly_with_density():
    from dataclasses import replace

    lam_low = build_laminate(CARBON_EPOXY_UD, LaminateComposition(1, 1, 1))
    high_density_material = replace(CARBON_EPOXY_UD, density=2.0 * CARBON_EPOXY_UD.density)
    lam_high = build_laminate(high_density_material, LaminateComposition(1, 1, 1))

    mass_low = idealized_dome_shell_mass(lam_low, R)
    mass_high = idealized_dome_shell_mass(lam_high, R)
    assert mass_high == pytest.approx(2.0 * mass_low)


def test_dome_mass_scales_linearly_with_thickness():
    lam_thin = build_laminate(CARBON_EPOXY_UD, LaminateComposition(1, 0, 0))  # 2 plies
    lam_thick = build_laminate(CARBON_EPOXY_UD, LaminateComposition(2, 0, 0))  # 4 plies (2x thickness)
    mass_thin = idealized_dome_shell_mass(lam_thin, R)
    mass_thick = idealized_dome_shell_mass(lam_thick, R)
    assert mass_thick == pytest.approx(2.0 * mass_thin)


def test_dome_mass_scales_linearly_with_ply_count_at_fixed_composition_ratio():
    lam_small = build_laminate(CARBON_EPOXY_UD, LaminateComposition(1, 1, 1))  # 8 plies
    lam_large = build_laminate(CARBON_EPOXY_UD, LaminateComposition(2, 2, 2))  # 16 plies
    mass_small = idealized_dome_shell_mass(lam_small, R)
    mass_large = idealized_dome_shell_mass(lam_large, R)
    assert mass_large == pytest.approx(2.0 * mass_small)


def test_dome_mass_rejects_mixed_materials():
    from dataclasses import replace

    other_material = replace(CARBON_EPOXY_UD, density=CARBON_EPOXY_UD.density * 1.5)
    plies = (Ply(CARBON_EPOXY_UD, 0.0), Ply(other_material, 90.0))
    laminate = Laminate(plies)
    with pytest.raises(ValueError):
        idealized_dome_shell_mass(laminate, R)


# --- Feasibility ---------------------------------------------------------------


def test_known_thin_dome_candidate_is_infeasible():
    composition = LaminateComposition(half_n0=1, half_n45=1, half_n90=1)  # 8 plies
    result = evaluate_dome_candidate(CARBON_EPOXY_UD, composition, R, P)
    assert not result.is_multi_criterion_feasible
    assert result.analysis.max_stress.failure_index > 1.0


def test_known_thick_dome_candidate_is_feasible():
    composition = LaminateComposition(half_n0=5, half_n45=0, half_n90=6)  # 22 plies
    result = evaluate_dome_candidate(CARBON_EPOXY_UD, composition, R, P)
    assert result.is_multi_criterion_feasible


# --- Multi-criterion subset ------------------------------------------------------


def test_multi_criterion_dome_feasible_implies_max_stress_feasible():
    _, results = _all_results()
    for r in results:
        if r.is_multi_criterion_feasible:
            assert r.analysis.max_stress.failure_index < 1.0


# --- Winner recomputation --------------------------------------------------------


def test_dome_winner_recomputation_matches():
    _, results = _all_results()
    winner = select_minimum_mass_multi_criterion_feasible_dome(results)
    assert winner is not None

    laminate = build_laminate(CARBON_EPOXY_UD, winner.composition)
    assert laminate.total_thickness == pytest.approx(winner.analysis.laminate_thickness)

    Nm = meridional_membrane_resultant(P, R)
    Nc = circumferential_membrane_resultant(P, R)
    A = extensional_matrix(laminate)
    eps0 = solve_membrane_strain(A, [Nm, Nc, 0.0])
    assert np.allclose(eps0, winner.analysis.eps0)

    recomputed = analyze_dome_laminate(laminate, P, R)
    assert recomputed.max_stress.failure_index == pytest.approx(winner.analysis.max_stress.failure_index)
    assert recomputed.tsai_hill.failure_index == pytest.approx(winner.analysis.tsai_hill.failure_index)
    assert recomputed.tsai_wu.failure_index == pytest.approx(winner.analysis.tsai_wu.failure_index)

    mass = idealized_dome_shell_mass(laminate, R)
    assert mass == pytest.approx(winner.dome_mass)


# --- True minimum mass -----------------------------------------------------------


def test_dome_winner_is_truly_minimum_mass_among_multi_feasible():
    _, results = _all_results()
    winner = select_minimum_mass_multi_criterion_feasible_dome(results)
    feasible_masses = [r.dome_mass for r in results if r.is_multi_criterion_feasible]
    assert winner.dome_mass == pytest.approx(min(feasible_masses))


def test_dome_winner_stable_under_wider_search_range():
    """The minimum-mass winner found in [8, 24] must be the same winner
    found in a much wider range -- i.e. [8, 24] already contains the
    true minimum, it is not an artificially truncated search."""
    _, narrow_results = _all_results(8, 24)
    _, wide_results = _all_results(8, 40)

    narrow_winner = select_minimum_mass_multi_criterion_feasible_dome(narrow_results)
    wide_winner = select_minimum_mass_multi_criterion_feasible_dome(wide_results)

    assert narrow_winner.composition == wide_winner.composition
    assert narrow_winner.dome_mass == pytest.approx(wide_winner.dome_mass)


def test_no_feasible_dome_candidate_in_deliberately_narrow_range():
    """Confirms the documented finding that [8, 20] plies has ZERO
    multi-criterion-feasible candidates for this material/pressure/radius,
    which is why the range was deliberately revised to [8, 24]."""
    _, results = _all_results(8, 20)
    assert all(not r.is_multi_criterion_feasible for r in results)
    assert select_minimum_mass_multi_criterion_feasible_dome(results) is None


# --- Pressure scaling sanity -------------------------------------------------------


def test_increased_pressure_increases_failure_demand_at_fixed_laminate():
    composition = LaminateComposition(half_n0=5, half_n45=0, half_n90=6)
    laminate = build_laminate(CARBON_EPOXY_UD, composition)

    low_p_result = analyze_dome_laminate(laminate, 2.0e6, R)
    high_p_result = analyze_dome_laminate(laminate, 4.0e6, R)

    assert high_p_result.max_stress.failure_index > low_p_result.max_stress.failure_index
    assert high_p_result.tsai_hill.failure_index > low_p_result.tsai_hill.failure_index
    assert high_p_result.tsai_wu.failure_index > low_p_result.tsai_wu.failure_index
