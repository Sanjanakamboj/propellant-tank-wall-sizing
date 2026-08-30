import numpy as np
import pytest

from tankwall.composite.lamina import CompositeLamina
from tankwall.composite.laminate import Laminate, Ply, extensional_matrix, solve_membrane_strain
from tankwall.composite.resultants import axial_membrane_resultant, hoop_membrane_resultant
from tankwall.composite.stiffness import reduced_stiffness_matrix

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

R = 0.5
P = 3.0e6


def test_ply_count_and_total_thickness():
    plies = tuple(Ply(MATERIAL, a) for a in (0, 45, -45, 90))
    lam = Laminate(plies)
    assert lam.ply_count == 4
    assert lam.total_thickness == pytest.approx(4 * MATERIAL.ply_thickness)
    assert lam.stacking_sequence == (0, 45, -45, 90)


def test_single_0deg_laminate_A_equals_Qt():
    ply = Ply(MATERIAL, 0.0)
    lam = Laminate((ply,))
    A = extensional_matrix(lam)
    Q = reduced_stiffness_matrix(MATERIAL.E1, MATERIAL.E2, MATERIAL.G12, MATERIAL.nu12)
    expected_A = Q * MATERIAL.ply_thickness
    assert np.allclose(A, expected_A)


def test_single_0deg_laminate_solved_strain_satisfies_N_equals_A_eps():
    ply = Ply(MATERIAL, 0.0)
    lam = Laminate((ply,))
    A = extensional_matrix(lam)
    Nx = axial_membrane_resultant(P, R)
    Ny = hoop_membrane_resultant(P, R)
    N = np.array([Nx, Ny, 0.0])

    eps = solve_membrane_strain(A, N)

    # Back-substitute independently.
    N_check = A @ eps
    assert np.allclose(N_check, N, rtol=1e-8)


def test_90deg_dominated_laminate_is_stiffer_in_hoop_than_0deg_dominated():
    """Under the stated coordinate convention (global y = hoop), a
    laminate with more 0-degree plies is stiff in the AXIAL (x)
    direction, while a laminate with more 90-degree plies is stiff in
    the HOOP (y) direction -- i.e. a 90-degree ply puts its strong
    fiber direction into the hoop direction."""
    zero_dominated = Laminate(tuple(Ply(MATERIAL, a) for a in (0, 0, 0, 90)))
    ninety_dominated = Laminate(tuple(Ply(MATERIAL, a) for a in (90, 90, 90, 0)))

    A_zero = extensional_matrix(zero_dominated)
    A_ninety = extensional_matrix(ninety_dominated)

    # A22 (hoop-direction extensional stiffness) must be larger for the
    # 90-dominated laminate than for the 0-dominated laminate.
    assert A_ninety[1, 1] > A_zero[1, 1]
    # And conversely for A11 (axial-direction extensional stiffness).
    assert A_zero[0, 0] > A_ninety[0, 0]


def test_90deg_dominated_laminate_has_lower_hoop_strain_under_pressure():
    """A stiffer hoop direction should produce LOWER hoop strain for the
    same hoop resultant Ny -- verified numerically via the full solve,
    not merely asserted from stiffness alone."""
    zero_dominated = Laminate(tuple(Ply(MATERIAL, a) for a in (0, 0, 0, 90)))
    ninety_dominated = Laminate(tuple(Ply(MATERIAL, a) for a in (90, 90, 90, 0)))

    Nx, Ny = axial_membrane_resultant(P, R), hoop_membrane_resultant(P, R)
    N = np.array([Nx, Ny, 0.0])

    eps_zero = solve_membrane_strain(extensional_matrix(zero_dominated), N)
    eps_ninety = solve_membrane_strain(extensional_matrix(ninety_dominated), N)

    assert eps_ninety[1] < eps_zero[1]  # eps_y (hoop strain)


def test_balanced_plus_minus_45_laminate_cancels_A16_A26():
    lam = Laminate(tuple(Ply(MATERIAL, a) for a in (45, -45, -45, 45)))
    A = extensional_matrix(lam)
    assert A[0, 2] == pytest.approx(0.0, abs=1e-6)
    assert A[1, 2] == pytest.approx(0.0, abs=1e-6)


def test_unbalanced_laminate_has_nonzero_A16_A26():
    lam = Laminate(tuple(Ply(MATERIAL, a) for a in (45, 45, 45, 45)))
    A = extensional_matrix(lam)
    assert abs(A[0, 2]) > 1.0
    assert abs(A[1, 2]) > 1.0


def test_empty_laminate_rejected():
    with pytest.raises(ValueError):
        Laminate(())


def test_solve_membrane_strain_rejects_singular_A():
    singular_A = np.zeros((3, 3))
    with pytest.raises(ValueError):
        solve_membrane_strain(singular_A, [1.0, 1.0, 0.0])


def test_solve_membrane_strain_rejects_wrong_shapes():
    A = np.eye(3)
    with pytest.raises(ValueError):
        solve_membrane_strain(A, [1.0, 1.0])
    with pytest.raises(ValueError):
        solve_membrane_strain(np.eye(2), [1.0, 1.0, 0.0])
