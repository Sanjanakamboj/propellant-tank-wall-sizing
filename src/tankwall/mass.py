"""Cylindrical barrel shell mass.

Thin-shell approximation:

    m = rho * (2 * pi * r * L) * t

where (2*pi*r*L) is the barrel's mid-surface (curved) area and t is
the uniform wall thickness. This is the standard thin-wall shell mass
approximation and is used as the primary mass model in this session.

An exact annular-cylinder volume is also provided as a verification /
sensitivity check:

    V_wall = pi * [(r + t)^2 - r^2] * L

For t << r these two masses agree closely; they diverge as t/r grows,
consistent with the thin-wall applicability limits documented in
applicability.py.

EXCLUDED from this mass model (barrel-only, thin-shell scope):
    - dome / end-cap mass,
    - welds and joints,
    - fittings, bosses, and penetrations,
    - local reinforcements (pads, doublers, skirt attachments).

This is a structural cylindrical-barrel shell mass only, not a total
tank mass.
"""

import math


def cylindrical_shell_mass(density: float, radius: float, length: float, thickness: float) -> float:
    """Thin-shell approximation: m = rho * (2*pi*r*L) * t."""
    _validate(density, radius, length, thickness)
    mid_surface_area = 2.0 * math.pi * radius * length
    return density * mid_surface_area * thickness


def exact_annular_cylinder_mass(density: float, radius: float, length: float, thickness: float) -> float:
    """Exact mass using the annular-cylinder volume:

    V_wall = pi * [(r + t)^2 - r^2] * L

    `radius` is the internal radius (consistent with the rest of this
    package); the wall occupies r to r+t.
    """
    _validate(density, radius, length, thickness)
    volume = math.pi * ((radius + thickness) ** 2 - radius ** 2) * length
    return density * volume


def _validate(density: float, radius: float, length: float, thickness: float) -> None:
    for value, name in (
        (density, "density"),
        (radius, "radius"),
        (length, "length"),
        (thickness, "thickness"),
    ):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")
