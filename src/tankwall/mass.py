"""Cylindrical barrel and hemispherical dome shell mass.

Cylindrical barrel thin-shell approximation:

    m = rho * (2 * pi * r * L) * t

where (2*pi*r*L) is the barrel's mid-surface (curved) area and t is
the uniform wall thickness. This is the standard thin-wall shell mass
approximation and is used as the primary barrel mass model.

An exact annular-cylinder volume is also provided as a verification /
sensitivity check:

    V_wall = pi * [(r + t)^2 - r^2] * L

For t << r these two masses agree closely; they diverge as t/r grows,
consistent with the thin-wall applicability limits documented in
applicability.py.

Hemispherical dome (two hemispheres = one sphere) thin-shell
approximation (Session 3):

    A_d = 4 * pi * r^2
    m_d = rho * (4 * pi * r^2) * t_d

An exact spherical-shell volume is also provided as a verification
check:

    V_shell = (4/3) * pi * [(r + t)^3 - r^3]

EXCLUDED from all mass models in this module (thin-shell, barrel +
hemispherical-dome scope):
    - welds and joints,
    - fittings, bosses, and penetrations,
    - local reinforcements (pads, doublers, skirt attachments),
    - insulation, plumbing, and supports.

These are structural shell masses only, not a total (dry) tank mass.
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


def spherical_shell_mass(density: float, radius: float, thickness: float) -> float:
    """Thin-shell mass of two hemispherical domes (= one full sphere):

        A_d = 4 * pi * r^2
        m_d = rho * A_d * t_d
    """
    _validate_no_length(density, radius, thickness)
    area = 4.0 * math.pi * radius ** 2
    return density * area * thickness


def exact_spherical_shell_mass(density: float, radius: float, thickness: float) -> float:
    """Exact mass using the spherical-shell volume:

        V_shell = (4/3) * pi * [(r + t)^3 - r^3]

    `radius` is the internal radius; the shell occupies r to r+t. Used
    only as a verification check against `spherical_shell_mass`.
    """
    _validate_no_length(density, radius, thickness)
    volume = (4.0 / 3.0) * math.pi * ((radius + thickness) ** 3 - radius ** 3)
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


def _validate_no_length(density: float, radius: float, thickness: float) -> None:
    for value, name in (
        (density, "density"),
        (radius, "radius"),
        (thickness, "thickness"),
    ):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")
