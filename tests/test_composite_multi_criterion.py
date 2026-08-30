import pytest

from tankwall.composite.lamina import CompositeLamina
from tankwall.composite.laminate import Laminate, Ply, extensional_matrix, solve_membrane_strain
from tankwall.composite.ply_stress import recover_ply_stresses
from tankwall.composite.resultants import axial_membrane_resultant, hoop_membrane_resultant
from tankwall.composite.failure import (
    evaluate_all_criteria_laminate,
    max_stress_laminate_failure,
    tsai_hill_laminate_failure,
    tsai_wu_laminate_failure,
)

MATERIAL = CompositeLamina(
    name="Carbon/epoxy UD (illustrative)",
    E1=140e9,
    E2=10e9,
    G12=5e9,
    nu12=0.30,
    density=1600.0,
    ply_thickness=0.000125,
    Xt=1500e6,
    Xc=1200e6,
    Yt=50e6,
    Yc=200e6,
    S=70e6,
)

R, P = 0.5, 3.0e6


def _eps0_for(laminate):
    Nx, Ny = axial_membrane_resultant(P, R), hoop_membrane_resultant(P, R)
    A = extensional_matrix(laminate)
    return solve_membrane_strain(A, [Nx, Ny, 0.0])


def test_evaluate_all_criteria_bundles_consistent_governing_results():
    laminate = Laminate(tuple(Ply(MATERIAL, a) for a in (0, 45, -45, 90, 90, -45, 45, 0)))
    eps0 = _eps0_for(laminate)
    ply_results = recover_ply_stresses(laminate, eps0)

    bundled = evaluate_all_criteria_laminate(laminate, ply_results)
    independent_ms = max_stress_laminate_failure(laminate, ply_results)
    independent_th = tsai_hill_laminate_failure(laminate, ply_results)
    independent_tw = tsai_wu_laminate_failure(laminate, ply_results)

    assert bundled.max_stress.failure_index == pytest.approx(independent_ms.failure_index)
    assert bundled.tsai_hill.failure_index == pytest.approx(independent_th.failure_index)
    assert bundled.tsai_wu.failure_index == pytest.approx(independent_tw.failure_index)


def test_feasibility_flags_reflect_thresholds():
    # A very thin laminate -- should fail all three criteria.
    thin = Laminate(tuple(Ply(MATERIAL, a) for a in (0, 45, -45, 90, 90, -45, 45, 0)))
    eps0_thin = _eps0_for(thin)
    bundled_thin = evaluate_all_criteria_laminate(thin, recover_ply_stresses(thin, eps0_thin))
    assert bundled_thin.is_max_stress_feasible == (bundled_thin.max_stress.failure_index < 1.0)
    assert bundled_thin.is_tsai_hill_feasible == (bundled_thin.tsai_hill.failure_index < 1.0)
    assert bundled_thin.is_tsai_wu_feasible == (bundled_thin.tsai_wu.failure_index < 1.0)
    assert bundled_thin.is_multi_criterion_feasible == (
        bundled_thin.is_max_stress_feasible
        and bundled_thin.is_tsai_hill_feasible
        and bundled_thin.is_tsai_wu_feasible
    )


def test_multi_criterion_feasible_implies_max_stress_feasible():
    """is_multi_criterion_feasible is strictly stronger than (a subset
    of) is_max_stress_feasible -- never the other way around."""
    thick = Laminate(
        tuple(
            Ply(MATERIAL, a)
            for a in (45,) * 6 + (-45,) * 6 + (90,) * 2 + (90,) * 2 + (-45,) * 6 + (45,) * 6
        )
    )
    eps0 = _eps0_for(thick)
    bundled = evaluate_all_criteria_laminate(thick, recover_ply_stresses(thick, eps0))
    if bundled.is_multi_criterion_feasible:
        assert bundled.is_max_stress_feasible
