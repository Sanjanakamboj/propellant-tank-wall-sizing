import math

import numpy as np
import pytest

from tankwall.composite.lamina import CompositeLamina
from tankwall.composite.laminate import Laminate, Ply, extensional_matrix, solve_membrane_strain
from tankwall.composite.ply_stress import recover_ply_stresses, transform_strain_to_material
from tankwall.composite.resultants import axial_membrane_resultant, hoop_membrane_resultant
from tankwall.composite.stiffness import reduced_stiffness_matrix, transformed_stiffness_matrix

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


def test_strain_transform_identity_at_zero_degrees():
    eps_global = np.array([0.001, 0.002, 0.0005])
    eps_material = transform_strain_to_material(eps_global, 0.0)
    assert np.allclose(eps_material, eps_global)


def test_strain_transform_swaps_axes_at_90_degrees():
    eps_global = np.array([0.001, 0.002, 0.0])
    eps_material = transform_strain_to_material(eps_global, 90.0)
    assert eps_material[0] == pytest.approx(0.002)
    assert eps_material[1] == pytest.approx(0.001)


def test_stress_recovery_consistent_with_independently_transformed_global_stress():
    """For a representative ply angle, the material-axis stress computed
    via (strain transform -> Q) must match the stress obtained by an
    INDEPENDENT path: (Qbar -> global stress -> stress transform)."""
    theta = 30.0
    eps0 = np.array([4.0e-3, 9.0e-3, 1.5e-3])

    # Path 1 (as implemented in ply_stress.py): transform strain, then apply Q.
    eps_material = transform_strain_to_material(eps0, theta)
    Q = reduced_stiffness_matrix(MATERIAL.E1, MATERIAL.E2, MATERIAL.G12, MATERIAL.nu12)
    sigma_material_path1 = Q @ eps_material

    # Path 2 (independent check): global stress via Qbar, then stress transform.
    Qbar = transformed_stiffness_matrix(Q, theta)
    sigma_global = Qbar @ eps0

    m = math.cos(math.radians(theta))
    n = math.sin(math.radians(theta))
    sx, sy, txy = sigma_global
    sigma1 = sx * m * m + sy * n * n + 2.0 * txy * m * n
    sigma2 = sx * n * n + sy * m * m - 2.0 * txy * m * n
    tau12 = -sx * m * n + sy * m * n + txy * (m * m - n * n)
    sigma_material_path2 = np.array([sigma1, sigma2, tau12])

    assert np.allclose(sigma_material_path1, sigma_material_path2, rtol=1e-8)


def test_recover_ply_stresses_returns_one_result_per_ply():
    lam = Laminate(tuple(Ply(MATERIAL, a) for a in (0, 45, -45, 90)))
    A = extensional_matrix(lam)
    Nx, Ny = axial_membrane_resultant(3.0e6, 0.5), hoop_membrane_resultant(3.0e6, 0.5)
    eps0 = solve_membrane_strain(A, [Nx, Ny, 0.0])

    results = recover_ply_stresses(lam, eps0)
    assert len(results) == 4
    for i, result in enumerate(results):
        assert result.ply_index == i
        assert len(result.material_strain) == 3
        assert len(result.material_stress) == 3


def test_transform_strain_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        transform_strain_to_material([1.0, 2.0], 0.0)
    with pytest.raises(ValueError):
        transform_strain_to_material([1.0, 2.0, math.nan], 0.0)
    with pytest.raises(ValueError):
        transform_strain_to_material([1.0, 2.0, 3.0], math.inf)
