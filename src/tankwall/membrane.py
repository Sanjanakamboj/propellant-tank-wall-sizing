"""Thin-wall cylindrical membrane stress equations.

Standard closed-end thin cylindrical pressure vessel relations:

    hoop (circumferential) stress:      sigma_h = p * r / t
    longitudinal (axial) stress:        sigma_l = p * r / (2 * t)

Assumptions (all required for these relations to be valid):
    - Thin wall: t << r (see applicability.py for the explicit check).
    - Axisymmetric internal pressure, uniform over the barrel.
    - Closed ends (pressure reacted axially by the cylinder itself,
      e.g. via end caps/domes), producing the factor-of-2 axial relief.
    - Membrane behavior only: stresses are uniform through the wall
      thickness (no bending, no through-thickness gradient).
    - Uniform wall thickness.
    - No local discontinuities (nozzles, manholes, dome-to-barrel
      knuckles, support attachments).
    - No weld or joint efficiency reduction.
    - No external mechanical loads (only internal differential pressure).

For this idealized closed-cylinder case, hoop stress is exactly twice
longitudinal stress: sigma_h / sigma_l == 2.

All inputs/outputs are SI: pressure in Pa, radius/thickness in m,
stress in Pa.
"""

import math


def hoop_stress(pressure: float, radius: float, thickness: float) -> float:
    """Hoop (circumferential) membrane stress: sigma_h = p * r / t."""
    _validate(pressure, radius, thickness)
    return pressure * radius / thickness


def longitudinal_stress(pressure: float, radius: float, thickness: float) -> float:
    """Longitudinal (axial) membrane stress: sigma_l = p * r / (2 * t)."""
    _validate(pressure, radius, thickness)
    return pressure * radius / (2.0 * thickness)


def _validate(pressure: float, radius: float, thickness: float) -> None:
    for value, name in ((pressure, "pressure"), (radius, "radius"), (thickness, "thickness")):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")
