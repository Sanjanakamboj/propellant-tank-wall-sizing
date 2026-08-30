"""Ply-level strain transformation and material-axis stress recovery.

Since this session is membrane-only (no bending/curvature), the
mid-plane membrane strain eps0 = [eps_x, eps_y, gamma_xy]^T is CONSTANT
through the laminate thickness and is shared by every ply — there is no
top/bottom surface distinction to recover here. This stops being true
once bending or dome (curved-shell) effects are introduced in later
sessions; do not assume constant through-thickness strain there.

For each ply, at orientation theta (see stiffness.py for the sign
convention), the global strain is transformed into material (1-2)
axes using the standard strain transformation (engineering shear,
m = cos(theta), n = sin(theta)):

    eps1  =  m^2*eps_x + n^2*eps_y + m*n*gamma_xy
    eps2  =  n^2*eps_x + m^2*eps_y - m*n*gamma_xy
    gamma12 = -2*m*n*eps_x + 2*m*n*eps_y + (m^2-n^2)*gamma_xy

Material-axis ply stress is then recovered directly from the
material-axes reduced stiffness Q (NOT the transformed Qbar):

    [sigma1, sigma2, tau12]^T = Q @ [eps1, eps2, gamma12]^T
"""

from dataclasses import dataclass
import math

import numpy as np

from .laminate import Laminate
from .stiffness import reduced_stiffness_matrix


@dataclass(frozen=True)
class PlyStressResult:
    """Material-axis strain and stress state for one ply.

    Attributes:
        ply_index: Index of this ply within the laminate's stacking
            sequence (0-based, in stacking order).
        angle_deg: This ply's orientation, degrees.
        material_strain: (eps1, eps2, gamma12) in material axes.
        material_stress: (sigma1, sigma2, tau12) in material axes, Pa.
    """

    ply_index: int
    angle_deg: float
    material_strain: "tuple[float, float, float]"
    material_stress: "tuple[float, float, float]"


def transform_strain_to_material(eps_global: "np.ndarray | tuple[float, float, float]", theta_deg: float) -> np.ndarray:
    """Transform global strain [eps_x, eps_y, gamma_xy] into material
    axes [eps1, eps2, gamma12] for a ply at orientation `theta_deg`
    (see module docstring for the transformation)."""
    eps = np.asarray(eps_global, dtype=float)
    if eps.shape != (3,):
        raise ValueError(f"eps_global must be a length-3 vector, got shape {eps.shape!r}")
    if not np.all(np.isfinite(eps)):
        raise ValueError(f"eps_global must be finite, got {eps!r}")
    if not math.isfinite(theta_deg):
        raise ValueError(f"theta_deg must be finite, got {theta_deg!r}")

    eps_x, eps_y, gamma_xy = eps
    theta = math.radians(theta_deg)
    m = math.cos(theta)
    n = math.sin(theta)

    eps1 = m * m * eps_x + n * n * eps_y + m * n * gamma_xy
    eps2 = n * n * eps_x + m * m * eps_y - m * n * gamma_xy
    gamma12 = -2.0 * m * n * eps_x + 2.0 * m * n * eps_y + (m * m - n * n) * gamma_xy

    return np.array([eps1, eps2, gamma12])


def recover_ply_stresses(laminate: Laminate, eps0: "np.ndarray | tuple[float, float, float]") -> "list[PlyStressResult]":
    """Recover material-axis strain and stress for every ply in the
    laminate from the shared membrane strain state `eps0`."""
    results = []
    for i, ply in enumerate(laminate.plies):
        material_strain = transform_strain_to_material(eps0, ply.angle_deg)
        Q = reduced_stiffness_matrix(
            ply.material.E1, ply.material.E2, ply.material.G12, ply.material.nu12
        )
        material_stress = Q @ material_strain
        results.append(
            PlyStressResult(
                ply_index=i,
                angle_deg=ply.angle_deg,
                material_strain=tuple(material_strain.tolist()),
                material_stress=tuple(material_stress.tolist()),
            )
        )
    return results
