"""Pressure-induced cylindrical membrane resultants (per unit length).

Coordinate convention:
    global x = tank axial (longitudinal) direction
    global y = tank circumferential (hoop) direction

For a thin-walled cylindrical shell under internal differential
pressure `p` (Pa) with internal radius `r` (m), closed ends, and no
external mechanical loads:

    N_x = p * r / 2      (axial membrane resultant, N/m)
    N_y = p * r          (hoop membrane resultant, N/m)
    N_xy = 0             (axisymmetric pressure-only baseline: no
                           in-plane shear resultant)

These are THICKNESS-INDEPENDENT force-per-unit-length quantities — the
correct inputs to Classical Lamination Theory (`N = A @ eps0`), unlike
the metallic membrane STRESSES in `tankwall.membrane`, which already
divide by thickness. N_y = 2 * N_x always, for the same reason the
metallic hoop stress is twice the longitudinal stress (see
`tankwall.membrane`) — same physics, different (thickness-independent)
quantity, kept in a separate module from the metallic stress relations.
"""

import math


def axial_membrane_resultant(pressure: float, radius: float) -> float:
    """Axial (global x) membrane resultant: N_x = p * r / 2, N/m."""
    _validate(pressure, radius)
    return pressure * radius / 2.0


def hoop_membrane_resultant(pressure: float, radius: float) -> float:
    """Hoop (global y) membrane resultant: N_y = p * r, N/m."""
    _validate(pressure, radius)
    return pressure * radius


def _validate(pressure: float, radius: float) -> None:
    for value, name in ((pressure, "pressure"), (radius, "radius")):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")
