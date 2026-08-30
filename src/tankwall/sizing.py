"""Required-thickness sizing (inversion of the thin-wall membrane relations).

Inverting the hoop and longitudinal membrane stress relations for an
allowable membrane stress sigma_allow gives:

    t_h = p * r / sigma_allow            (from sigma_h = p*r/t)
    t_l = p * r / (2 * sigma_allow)      (from sigma_l = p*r/(2t))

The required (governing) thickness is the larger of the two:

    t_req = max(t_h, t_l)

For the ideal closed-cylinder case this always evaluates to t_h,
since t_l = t_h / 2 algebraically — but that is not hard-coded here;
both values are computed and compared explicitly so the result
structure documents the comparison rather than assuming it.

The allowable stress (sigma_allow) is deliberately NOT computed inside
this module. Callers must pass it in explicitly (e.g. derived from a
chosen material strength divided by a stated design factor via
`allowable_stress_from_material`), so it is always visible which
strength basis (yield vs. ultimate) and which factor were used.
"""

from dataclasses import dataclass
import math

from .materials import MetallicMaterial


@dataclass(frozen=True)
class ThicknessResult:
    """Result of a required-thickness calculation.

    Attributes:
        hoop_thickness: Thickness required to limit hoop stress to
            sigma_allow, m.
        longitudinal_thickness: Thickness required to limit longitudinal
            stress to sigma_allow, m.
        governing_thickness: max(hoop_thickness, longitudinal_thickness), m.
        governing_direction: "hoop" or "longitudinal", identifying which
            of the two requirements governs.
    """

    hoop_thickness: float
    longitudinal_thickness: float
    governing_thickness: float
    governing_direction: str


def required_thickness(pressure: float, radius: float, allowable_stress: float) -> ThicknessResult:
    """Compute required wall thickness from both membrane directions and
    identify the governing (larger) value.

    t_h = p*r / sigma_allow
    t_l = p*r / (2*sigma_allow)
    """
    for value, name in (
        (pressure, "pressure"),
        (radius, "radius"),
        (allowable_stress, "allowable_stress"),
    ):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")

    hoop_thickness = pressure * radius / allowable_stress
    longitudinal_thickness = pressure * radius / (2.0 * allowable_stress)

    if hoop_thickness >= longitudinal_thickness:
        governing_thickness = hoop_thickness
        governing_direction = "hoop"
    else:
        governing_thickness = longitudinal_thickness
        governing_direction = "longitudinal"

    return ThicknessResult(
        hoop_thickness=hoop_thickness,
        longitudinal_thickness=longitudinal_thickness,
        governing_thickness=governing_thickness,
        governing_direction=governing_direction,
    )


def required_spherical_thickness(pressure: float, radius: float, allowable_stress: float) -> float:
    """Required spherical-shell (hemispherical dome) thickness, inverting
    sigma_s = p*r/(2t):

        t_s = p*r / (2*sigma_allow)

    Uses exactly the same pressure and allowable-stress arguments as
    `required_thickness` — no separate dome safety factor is introduced.
    Algebraically this always equals half of the cylindrical hoop
    thickness computed from the same (pressure, radius, allowable_stress)
    — see `required_thickness` — but that relationship is not hard-coded
    here; it emerges from the two independent formulas.
    """
    for value, name in (
        (pressure, "pressure"),
        (radius, "radius"),
        (allowable_stress, "allowable_stress"),
    ):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")

    return pressure * radius / (2.0 * allowable_stress)


def allowable_stress_from_material(
    material: MetallicMaterial,
    basis: str,
    design_factor: float,
) -> float:
    """Compute an allowable membrane stress from a material strength and
    an explicit design factor: sigma_allow = strength_basis / design_factor.

    Args:
        material: The metallic material.
        basis: Either "yield" or "ultimate" — which strength value is used.
        design_factor: Factor of safety applied (must be >= 1.0). The
            allowable is strength / design_factor, so a larger factor
            gives a smaller (more conservative) allowable.

    This function exists so the strength basis and factor are always
    explicit and traceable, rather than buried inside a thickness call.
    """
    if basis not in ("yield", "ultimate"):
        raise ValueError(f"basis must be 'yield' or 'ultimate', got {basis!r}")
    if not math.isfinite(design_factor):
        raise ValueError(f"design_factor must be finite, got {design_factor!r}")
    if design_factor < 1.0:
        raise ValueError(f"design_factor must be >= 1.0, got {design_factor!r}")

    strength = material.yield_strength if basis == "yield" else material.ultimate_strength
    return strength / design_factor
