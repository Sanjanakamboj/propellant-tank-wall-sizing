import numpy as np
import pytest

from tankwall.composite.barrel_sizing import (
    LaminateComposition,
    build_laminate,
    evaluate_barrel_candidate,
    generate_barrel_candidates,
    select_minimum_mass_feasible,
    select_minimum_mass_multi_criterion_feasible,
)
from tankwall.composite.laminate import extensional_matrix, solve_membrane_strain
from tankwall.composite.material_database import CARBON_EPOXY_UD
from tankwall.composite.mass import composite_barrel_mass
from tankwall.composite.ply_stress import recover_ply_stresses
from tankwall.composite.failure import (
    max_stress_laminate_failure,
    tsai_hill_laminate_failure,
    tsai_wu_laminate_failure,
)
from tankwall.composite.resultants import axial_membrane_resultant, hoop_membrane_resultant

R, L, P = 0.5, 1.5, 3.0e6


def _all_results():
    candidates = generate_barrel_candidates(8, 40)
    return candidates, [evaluate_barrel_candidate(CARBON_EPOXY_UD, c, R, L, P) for c in candidates]


# --- Session 5 exact reproduction (regression) ------------------------------


def test_session5_candidate_and_feasible_counts_unchanged():
    candidates, results = _all_results()
    assert len(candidates) == 933
    ms_feasible = [r for r in results if r.is_feasible]
    assert len(ms_feasible) == 152


def test_session5_winner_unchanged():
    _, results = _all_results()
    winner = select_minimum_mass_feasible(results)
    assert winner.ply_count == 28
    assert winner.laminate_thickness == pytest.approx(0.0035)
    assert winner.barrel_mass == pytest.approx(26.389378290154262, rel=1e-9)
    assert winner.governing.failure_index == pytest.approx(0.9509577260595942, rel=1e-9)
    assert winner.composition == LaminateComposition(half_n0=0, half_n45=6, half_n90=2)


# --- Session 5 winner under all three criteria ------------------------------


def test_session5_winner_fails_interaction_criteria():
    """The close-to-boundary, matrix-dominated Session 5 winner is
    expected to pass Maximum Stress but FAIL at least one interaction
    criterion -- this is the premise this session investigates."""
    composition = LaminateComposition(half_n0=0, half_n45=6, half_n90=2)
    result = evaluate_barrel_candidate(CARBON_EPOXY_UD, composition, R, L, P)

    assert result.is_feasible is True  # Max Stress: passes (as in Session 5)
    assert result.governing.failure_index == pytest.approx(0.9509577260595942, rel=1e-9)
    # At least one interaction criterion must NOT pass for this to be a
    # meaningful sensitivity check.
    assert not (result.tsai_hill.failure_index < 1.0 and result.tsai_wu.failure_index < 1.0)
    assert result.is_multi_criterion_feasible is False


# --- Multi-criterion search --------------------------------------------------


def test_multi_criterion_feasible_is_subset_of_max_stress_feasible():
    _, results = _all_results()
    for r in results:
        if r.is_multi_criterion_feasible:
            assert r.is_feasible


def test_multi_criterion_feasible_count_at_most_max_stress_feasible_count():
    _, results = _all_results()
    ms_count = sum(1 for r in results if r.is_feasible)
    multi_count = sum(1 for r in results if r.is_multi_criterion_feasible)
    assert multi_count <= ms_count


def test_multi_criterion_winner_recomputation_matches():
    candidates, results = _all_results()
    winner = select_minimum_mass_multi_criterion_feasible(results)
    assert winner is not None

    laminate = build_laminate(CARBON_EPOXY_UD, winner.composition)
    assert laminate.total_thickness == pytest.approx(winner.laminate_thickness)

    Nx, Ny = axial_membrane_resultant(P, R), hoop_membrane_resultant(P, R)
    A = extensional_matrix(laminate)
    eps0 = solve_membrane_strain(A, [Nx, Ny, 0.0])
    assert np.allclose(eps0, winner.eps0)

    ply_results = recover_ply_stresses(laminate, eps0)
    ms = max_stress_laminate_failure(laminate, ply_results)
    th = tsai_hill_laminate_failure(laminate, ply_results)
    tw = tsai_wu_laminate_failure(laminate, ply_results)

    assert ms.failure_index == pytest.approx(winner.governing.failure_index)
    assert th.failure_index == pytest.approx(winner.tsai_hill.failure_index)
    assert tw.failure_index == pytest.approx(winner.tsai_wu.failure_index)

    mass = composite_barrel_mass(laminate, R, L)
    assert mass == pytest.approx(winner.barrel_mass)


def test_multi_criterion_winner_is_truly_minimum_mass_among_multi_feasible():
    _, results = _all_results()
    winner = select_minimum_mass_multi_criterion_feasible(results)
    multi_feasible_masses = [r.barrel_mass for r in results if r.is_multi_criterion_feasible]
    assert winner.barrel_mass == pytest.approx(min(multi_feasible_masses))


def test_multi_criterion_winner_requires_more_mass_than_max_stress_winner():
    """Since multi-criterion feasibility is strictly stronger, its
    minimum-mass winner cannot be lighter than the Max-Stress-only
    winner (it may be the same laminate, or heavier)."""
    _, results = _all_results()
    ms_winner = select_minimum_mass_feasible(results)
    multi_winner = select_minimum_mass_multi_criterion_feasible(results)
    assert multi_winner.barrel_mass >= ms_winner.barrel_mass


def test_select_multi_criterion_returns_none_if_nothing_passes():
    tiny_candidates = generate_barrel_candidates(8, 8)
    tiny_results = [evaluate_barrel_candidate(CARBON_EPOXY_UD, c, R, L, P) for c in tiny_candidates]
    assert select_minimum_mass_multi_criterion_feasible(tiny_results) is None


# --- F12 override propagates through the search ------------------------------


def test_evaluate_barrel_candidate_F12_override_changes_tsai_wu_fi():
    composition = LaminateComposition(half_n0=0, half_n45=6, half_n90=2)
    default_result = evaluate_barrel_candidate(CARBON_EPOXY_UD, composition, R, L, P)
    override_result = evaluate_barrel_candidate(CARBON_EPOXY_UD, composition, R, L, P, F12=0.0)
    assert default_result.tsai_wu.failure_index != pytest.approx(override_result.tsai_wu.failure_index)
