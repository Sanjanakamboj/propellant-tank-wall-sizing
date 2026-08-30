import numpy as np
import pytest

from tankwall.composite.lamina import CompositeLamina
from tankwall.composite.laminate import Laminate, Ply, extensional_matrix, solve_membrane_strain
from tankwall.composite.dome_analysis import analyze_dome_laminate
from tankwall.composite.dome_resultants import circumferential_membrane_resultant, meridional_membrane_resultant
from tankwall.composite.ply_stress import recover_ply_stresses
from tankwall.composite.failure import (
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


def _laminate(angles):
    return Laminate(tuple(Ply(MATERIAL, a) for a in angles))


# --- Isotropic/equivalent-orientation sanity ---------------------------------


def test_quasi_isotropic_dome_laminate_has_approximately_equal_normal_strains():
    lam = _laminate((0, 45, -45, 90, 90, -45, 45, 0))
    result = analyze_dome_laminate(lam, P, R)
    eps_m, eps_c, _ = result.eps0
    assert eps_m == pytest.approx(eps_c, rel=1e-9)


def test_0_90_laminate_has_equal_normal_strains_by_construction():
    """[0/90]_s contains equal 0/90 content, so A11 == A22 exactly for
    this composition -- equal strain is a genuine consequence, not
    forced."""
    lam = _laminate((0, 90, 90, 0))
    result = analyze_dome_laminate(lam, P, R)
    eps_m, eps_c, _ = result.eps0
    assert eps_m == pytest.approx(eps_c)


def test_anisotropic_dome_laminate_does_not_force_exact_equal_strain():
    """A 0-degree-DOMINATED (asymmetric-in-composition) laminate should
    NOT have eps_m == eps_c -- equal strain is not assumed universally."""
    lam = _laminate((0, 0, 0, 90))
    result = analyze_dome_laminate(lam, P, R)
    eps_m, eps_c, _ = result.eps0
    assert eps_m != pytest.approx(eps_c, rel=1e-6)


# --- 0 vs 90 symmetry ---------------------------------------------------------


def test_0_dominated_vs_90_dominated_swap_strains_and_preserve_scalar_FI():
    lam_0dom = _laminate((0, 0, 0, 90))
    lam_90dom = _laminate((90, 90, 90, 0))

    r0 = analyze_dome_laminate(lam_0dom, P, R)
    r90 = analyze_dome_laminate(lam_90dom, P, R)

    # Strain components swap between the two mirrored-angle laminates.
    assert r0.eps0[0] == pytest.approx(r90.eps0[1])
    assert r0.eps0[1] == pytest.approx(r90.eps0[0])

    # Scalar failure indices are identical -- full symmetry of the
    # problem under simultaneous 0<->90 swap (both loading is already
    # equal-biaxial and the swap maps the laminate onto an equivalent
    # configuration).
    assert r0.max_stress.failure_index == pytest.approx(r90.max_stress.failure_index)
    assert r0.tsai_hill.failure_index == pytest.approx(r90.tsai_hill.failure_index)
    assert r0.tsai_wu.failure_index == pytest.approx(r90.tsai_wu.failure_index)


# --- Balanced +-45 behavior ---------------------------------------------------


def test_balanced_plus_minus_45_dome_laminate_cancels_A16_A26():
    lam = _laminate((45, -45, -45, 45))
    A = extensional_matrix(lam)
    assert A[0, 2] == pytest.approx(0.0, abs=1e-6)
    assert A[1, 2] == pytest.approx(0.0, abs=1e-6)


# --- Multi-criterion consistency (no dome-specific copies of the equations) --


def test_dome_analysis_matches_independently_called_criterion_functions():
    lam = _laminate((0, 45, -45, 90, 90, -45, 45, 0))
    result = analyze_dome_laminate(lam, P, R)

    Nm = meridional_membrane_resultant(P, R)
    Nc = circumferential_membrane_resultant(P, R)
    A = extensional_matrix(lam)
    eps0 = solve_membrane_strain(A, [Nm, Nc, 0.0])
    ply_results = recover_ply_stresses(lam, eps0)

    ms = max_stress_laminate_failure(lam, ply_results)
    th = tsai_hill_laminate_failure(lam, ply_results)
    tw = tsai_wu_laminate_failure(lam, ply_results)

    assert result.max_stress.failure_index == pytest.approx(ms.failure_index)
    assert result.tsai_hill.failure_index == pytest.approx(th.failure_index)
    assert result.tsai_wu.failure_index == pytest.approx(tw.failure_index)


# --- Resultant back-substitution ----------------------------------------------


@pytest.mark.parametrize(
    "angles",
    [
        (0, 90, 90, 0),
        (45, -45, -45, 45),
        (0, 45, -45, 90, 90, -45, 45, 0),
    ],
)
def test_resultant_back_substitution_recovers_prescribed_resultants(angles):
    lam = _laminate(angles)
    Nm = meridional_membrane_resultant(P, R)
    Nc = circumferential_membrane_resultant(P, R)

    A = extensional_matrix(lam)
    eps0 = solve_membrane_strain(A, [Nm, Nc, 0.0])
    N_check = A @ eps0

    assert N_check[0] == pytest.approx(Nm, rel=1e-8)
    assert N_check[1] == pytest.approx(Nc, rel=1e-8)
    assert N_check[2] == pytest.approx(0.0, abs=1e-6)


# --- Result structure ----------------------------------------------------------


def test_dome_analysis_result_fields():
    lam = _laminate((0, 90, 90, 0))
    result = analyze_dome_laminate(lam, P, R)
    assert result.ply_count == 4
    assert result.laminate_thickness == pytest.approx(4 * MATERIAL.ply_thickness)
    assert result.Nm == pytest.approx(750_000.0)
    assert result.Nc == pytest.approx(750_000.0)
    assert len(result.eps0) == 3
    assert result.max_stress.failure_index >= 0.0
    assert result.tsai_hill.failure_index >= 0.0


def test_dome_analysis_F12_override_changes_tsai_wu():
    lam = _laminate((0, 45, -45, 90, 90, -45, 45, 0))
    default_result = analyze_dome_laminate(lam, P, R)
    override_result = analyze_dome_laminate(lam, P, R, F12=0.0)
    assert default_result.tsai_wu.failure_index != pytest.approx(override_result.tsai_wu.failure_index)
