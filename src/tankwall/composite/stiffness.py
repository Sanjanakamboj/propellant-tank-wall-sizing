"""Orthotropic plane-stress reduced stiffness (Q) and its transformation
to global laminate axes (Qbar).

Angle convention: the ply angle `theta` is measured from the global
+x axis (tank axial direction) toward the global +y axis (tank hoop
direction), i.e. a standard counter-clockwise-positive rotation from
global x to the material 1 (fiber) axis, in RADIANS internally but
accepted here in DEGREES for readability (converted internally).

Stress/strain vector ordering used throughout this subpackage:
    [sigma_x, sigma_y, tau_xy]^T   and   [eps_x, eps_y, gamma_xy]^T
in global axes, and
    [sigma_1, sigma_2, tau_12]^T  and   [eps_1, eps_2, gamma_12]^T
in material axes. Shear strain is the ENGINEERING shear strain
(gamma = 2 * tensor shear strain) in both frames — this matches the Q
and Qbar matrices below, which are formulated to act on engineering
shear strain directly (sigma = Q @ [eps1, eps2, gamma12]^T).
"""

import math

import numpy as np


def reduced_stiffness_matrix(E1: float, E2: float, G12: float, nu12: float) -> np.ndarray:
    """Orthotropic plane-stress reduced stiffness matrix Q (material axes),
    3x3 numpy array ordered [[Q11,Q12,0],[Q12,Q22,0],[0,0,Q66]].

    nu21 = nu12 * E2 / E1   (Maxwell-Betti reciprocity)
    Q11  = E1 / (1 - nu12*nu21)
    Q22  = E2 / (1 - nu12*nu21)
    Q12  = nu12*E2 / (1 - nu12*nu21)  ( == nu21*E1 / (1 - nu12*nu21) )
    Q66  = G12
    """
    for value, name in ((E1, "E1"), (E2, "E2"), (G12, "G12")):
        if not math.isfinite(value) or value <= 0.0:
            raise ValueError(f"{name} must be a positive finite number, got {value!r}")
    if not math.isfinite(nu12) or nu12 <= 0.0 or nu12 >= 1.0:
        raise ValueError(f"nu12 must be in (0, 1), got {nu12!r}")

    nu21 = nu12 * E2 / E1
    denom = 1.0 - nu12 * nu21
    if denom <= 0.0:
        raise ValueError(
            f"Degenerate lamina: 1 - nu12*nu21 = {denom!r} <= 0 (nu12={nu12!r}, nu21={nu21!r})"
        )

    Q11 = E1 / denom
    Q22 = E2 / denom
    Q12 = nu12 * E2 / denom
    Q66 = G12

    Q = np.array(
        [
            [Q11, Q12, 0.0],
            [Q12, Q22, 0.0],
            [0.0, 0.0, Q66],
        ]
    )

    # Q must be symmetric by construction; assert it as a sanity guard
    # against a future edit breaking that invariant.
    assert np.allclose(Q, Q.T), "reduced stiffness matrix Q must be symmetric"
    return Q


def transformed_stiffness_matrix(Q: np.ndarray, theta_deg: float) -> np.ndarray:
    """Transform the material-axes reduced stiffness Q into the global
    (laminate) x-y axes for a ply oriented at `theta_deg` degrees (see
    module docstring for the angle sign convention).

    Standard CLT transformation (Jones, "Mechanics of Composite
    Materials"), with m = cos(theta), n = sin(theta):

        Qbar11 = Q11*m^4 + 2*(Q12+2*Q66)*m^2*n^2 + Q22*n^4
        Qbar12 = (Q11+Q22-4*Q66)*m^2*n^2 + Q12*(m^4+n^4)
        Qbar22 = Q11*n^4 + 2*(Q12+2*Q66)*m^2*n^2 + Q22*m^4
        Qbar16 = (Q11-Q12-2*Q66)*m^3*n - (Q22-Q12-2*Q66)*m*n^3
        Qbar26 = (Q11-Q12-2*Q66)*m*n^3 - (Q22-Q12-2*Q66)*m^3*n
        Qbar66 = (Q11+Q22-2*Q12-2*Q66)*m^2*n^2 + Q66*(m^4+n^4)

    At theta=0, Qbar == Q exactly. At theta=90, Qbar swaps the roles of
    Q11 and Q22 (the fiber direction now lies along global y). Qbar16
    and Qbar26 are zero at 0/90 and flip sign between +theta and
    -theta (odd in theta), consistent with them vanishing for a
    balanced +-theta laminate pair.
    """
    if not isinstance(Q, np.ndarray) or Q.shape != (3, 3):
        raise ValueError(f"Q must be a 3x3 numpy array, got shape {getattr(Q, 'shape', None)!r}")
    if not math.isfinite(theta_deg):
        raise ValueError(f"theta_deg must be finite, got {theta_deg!r}")

    Q11, Q12, Q22, Q66 = Q[0, 0], Q[0, 1], Q[1, 1], Q[2, 2]

    theta = math.radians(theta_deg)
    m = math.cos(theta)
    n = math.sin(theta)
    m2, n2 = m * m, n * n
    m4, n4 = m2 * m2, n2 * n2

    Qbar11 = Q11 * m4 + 2.0 * (Q12 + 2.0 * Q66) * m2 * n2 + Q22 * n4
    Qbar12 = (Q11 + Q22 - 4.0 * Q66) * m2 * n2 + Q12 * (m4 + n4)
    Qbar22 = Q11 * n4 + 2.0 * (Q12 + 2.0 * Q66) * m2 * n2 + Q22 * m4
    Qbar16 = (Q11 - Q12 - 2.0 * Q66) * (m**3) * n - (Q22 - Q12 - 2.0 * Q66) * m * (n**3)
    Qbar26 = (Q11 - Q12 - 2.0 * Q66) * m * (n**3) - (Q22 - Q12 - 2.0 * Q66) * (m**3) * n
    Qbar66 = (Q11 + Q22 - 2.0 * Q12 - 2.0 * Q66) * m2 * n2 + Q66 * (m4 + n4)

    return np.array(
        [
            [Qbar11, Qbar12, Qbar16],
            [Qbar12, Qbar22, Qbar26],
            [Qbar16, Qbar26, Qbar66],
        ]
    )
