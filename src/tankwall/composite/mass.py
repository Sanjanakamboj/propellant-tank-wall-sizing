"""Composite laminate cylindrical barrel mass.

Thin-shell approximation, structurally parallel to the metallic
`tankwall.mass.cylindrical_shell_mass` formula, but kept in the
composite subpackage since a laminate thickness is not a single scalar
input the way a metallic wall thickness is — it is the SUM of ply
thicknesses:

    t_laminate = sum_k t_k
    m_barrel   = rho * (2 * pi * r * L) * t_laminate

SINGLE-MATERIAL ONLY: this session does not define a mixed-material
homogenization rule, so a laminate whose plies have more than one
distinct density is explicitly REJECTED (ValueError) rather than
silently averaged.
"""

import math

from .laminate import Laminate


def composite_barrel_mass(laminate: Laminate, radius: float, length: float) -> float:
    """Cylindrical barrel mass for a single-material laminate:

        m = rho * (2*pi*r*L) * sum_k(t_k)
    """
    densities = {ply.material.density for ply in laminate.plies}
    if len(densities) > 1:
        raise ValueError(
            "composite_barrel_mass only supports a single-material laminate "
            f"(found {len(densities)} distinct ply densities: {sorted(densities)}); "
            "mixed-material laminates are not supported in this session."
        )

    for value, name in ((radius, "radius"), (length, "length")):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")

    density = next(iter(densities))
    mid_surface_area = 2.0 * math.pi * radius * length
    return density * mid_surface_area * laminate.total_thickness
