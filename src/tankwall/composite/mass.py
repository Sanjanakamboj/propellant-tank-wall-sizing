"""Composite laminate cylindrical barrel and hemispherical dome mass.

Thin-shell approximations, structurally parallel to the metallic
`tankwall.mass.cylindrical_shell_mass` / `spherical_shell_mass`
formulas, but kept in the composite subpackage since a laminate
thickness is not a single scalar input the way a metallic wall
thickness is — it is the SUM of ply thicknesses:

    t_laminate = sum_k t_k
    m_barrel   = rho * (2 * pi * r * L) * t_laminate         (barrel)
    m_dome     = rho * (4 * pi * r^2) * t_laminate            (two domes)

The dome formula uses the INNER REFERENCE AREA of two hemispheres
(= one full sphere, `4*pi*r^2`), matching the metallic dome mass
convention from Session 3. This is an IDEALIZED COMPOSITE DOME SHELL
MASS — not a complete COPV dome mass — because it excludes liner,
bosses, polar buildup, winding overlap, and junction reinforcement.

SINGLE-MATERIAL ONLY (both formulas): this project does not define a
mixed-material homogenization rule, so a laminate whose plies have more
than one distinct density is explicitly REJECTED (ValueError) rather
than silently averaged.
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


def idealized_dome_shell_mass(laminate: Laminate, radius: float) -> float:
    """Idealized combined mass of two hemispherical composite dome
    shells (single-material laminate), using the inner reference area
    of a full sphere:

        m_dome = rho * (4*pi*r^2) * sum_k(t_k)

    EXCLUDES liner, bosses, polar buildup, winding overlap, and
    junction reinforcement — this is an idealized shell mass, not a
    complete COPV dome mass.
    """
    densities = {ply.material.density for ply in laminate.plies}
    if len(densities) > 1:
        raise ValueError(
            "idealized_dome_shell_mass only supports a single-material laminate "
            f"(found {len(densities)} distinct ply densities: {sorted(densities)}); "
            "mixed-material laminates are not supported in this session."
        )

    if not math.isfinite(radius):
        raise ValueError(f"radius must be finite, got {radius!r}")
    if radius <= 0.0:
        raise ValueError(f"radius must be positive, got {radius!r}")

    density = next(iter(densities))
    area = 4.0 * math.pi * radius ** 2
    return density * area * laminate.total_thickness
