"""Laminate stacking sequence and the extensional stiffness matrix A.

This session is MEMBRANE-ONLY: only the extensional matrix A is
implemented (no B/D bending-coupling/bending matrices), because the
composite barrel analysis here has no curvature or bending — mid-plane
membrane strain is constant through the laminate thickness. This
assumption is not carried forward automatically once bending or dome
(curved-shell) effects are introduced in later sessions.

    A_ij = sum_k  Qbar_ij^(k) * t_k

    N = A @ eps0        eps0 = [eps_x, eps_y, gamma_xy]^T  (see
                        stiffness.py for the full vector-ordering and
                        shear-strain convention)

`solve_membrane_strain` uses `numpy.linalg.solve` (never an explicit
matrix inverse) and raises a clear error for a singular/degenerate A
matrix (e.g. an empty laminate, or a laminate whose stacking produces
a non-invertible extensional response).
"""

from dataclasses import dataclass
import math

import numpy as np

from .lamina import CompositeLamina
from .stiffness import reduced_stiffness_matrix, transformed_stiffness_matrix


@dataclass(frozen=True)
class Ply:
    """One ply in a laminate stacking sequence.

    Attributes:
        material: The lamina material for this ply.
        angle_deg: Ply orientation in degrees, per the sign convention
            documented in stiffness.py (measured from global +x toward
            global +y).
    """

    material: CompositeLamina
    angle_deg: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.angle_deg):
            raise ValueError(f"angle_deg must be finite, got {self.angle_deg!r}")

    @property
    def thickness(self) -> float:
        """This ply's thickness, m (from its material)."""
        return self.material.ply_thickness


@dataclass(frozen=True)
class Laminate:
    """An ordered laminate stacking sequence.

    Attributes:
        plies: Ordered tuple of `Ply`, from the first (bottom, e.g.
            innermost/liner-side) surface to the last (top/outermost).
            Stacking ORDER does not affect the membrane-only extensional
            matrix A (A_ij sums over plies independent of order), but
            the order is still stored explicitly for traceability and
            for future bending-matrix work.
    """

    plies: tuple

    def __post_init__(self) -> None:
        if len(self.plies) == 0:
            raise ValueError("Laminate must contain at least one ply")
        for i, ply in enumerate(self.plies):
            if not isinstance(ply, Ply):
                raise ValueError(f"plies[{i}] must be a Ply, got {type(ply)!r}")

    @property
    def ply_count(self) -> int:
        return len(self.plies)

    @property
    def total_thickness(self) -> float:
        """Total laminate thickness, m."""
        return sum(ply.thickness for ply in self.plies)

    @property
    def stacking_sequence(self) -> "tuple[float, ...]":
        """The ordered tuple of ply angles, degrees."""
        return tuple(ply.angle_deg for ply in self.plies)


def extensional_matrix(laminate: Laminate) -> np.ndarray:
    """Laminate extensional stiffness matrix A (3x3 numpy array):

        A_ij = sum_k Qbar_ij^(k) * t_k
    """
    A = np.zeros((3, 3))
    for ply in laminate.plies:
        Q = reduced_stiffness_matrix(
            ply.material.E1, ply.material.E2, ply.material.G12, ply.material.nu12
        )
        Qbar = transformed_stiffness_matrix(Q, ply.angle_deg)
        A += Qbar * ply.thickness
    return A


def solve_membrane_strain(A: np.ndarray, N: "np.ndarray | list[float] | tuple[float, float, float]") -> np.ndarray:
    """Solve N = A @ eps0 for the laminate mid-plane membrane strain
    eps0 = [eps_x, eps_y, gamma_xy]^T, using `numpy.linalg.solve` (never
    an explicit matrix inverse).

    Raises ValueError for a singular/near-singular (degenerate) A
    matrix rather than letting numpy return a garbage or NaN result.
    """
    if not isinstance(A, np.ndarray) or A.shape != (3, 3):
        raise ValueError(f"A must be a 3x3 numpy array, got shape {getattr(A, 'shape', None)!r}")

    N_vec = np.asarray(N, dtype=float)
    if N_vec.shape != (3,):
        raise ValueError(f"N must be a length-3 vector [Nx, Ny, Nxy], got shape {N_vec.shape!r}")
    if not np.all(np.isfinite(N_vec)):
        raise ValueError(f"N must be finite, got {N_vec!r}")

    # Guard against a singular/degenerate laminate before calling solve,
    # so the failure mode is a clear ValueError rather than a numpy
    # LinAlgError or a silently near-singular solution.
    if abs(np.linalg.det(A)) < 1e-9 * max(1.0, np.linalg.norm(A)) ** 3:
        raise ValueError(
            "Laminate extensional matrix A is singular or near-singular; "
            "cannot solve for membrane strain (degenerate laminate)."
        )

    try:
        eps0 = np.linalg.solve(A, N_vec)
    except np.linalg.LinAlgError as exc:
        raise ValueError(f"Failed to solve N = A @ eps0: {exc}") from exc

    return eps0
