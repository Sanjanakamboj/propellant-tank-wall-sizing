"""Pressure-induced membrane resultants for a thin spherical (hemispherical
dome) shell — kept separate from the cylindrical barrel resultants
(`resultants.py`) even though both are simple closed-form expressions,
so the two load states are never accidentally conflated.

For a thin-walled sphere under internal differential pressure `p` (Pa)
with internal radius `r` (m), the two principal membrane resultants
are EQUAL (equal biaxial membrane loading) — unlike the cylinder, which
has distinct axial and hoop resultants:

    N1 = N2 = p * r / 2      (both meridional and circumferential, N/m)
    N12 = 0                  (axisymmetric pressure-only baseline: no
                              in-plane shear resultant)

These are THICKNESS-INDEPENDENT force-per-unit-length quantities, the
correct inputs to CLT (`N = A @ eps0`) — see `dome_analysis.py` /
README.md "Dome local coordinate convention" for how the meridional and
circumferential directions map onto the laminate x-y axes used by the
CLT code.

Relationship to the cylindrical barrel resultants (same p, r):

    N_dome = N_x,barrel = N_y,barrel / 2

i.e. the dome resultant equals the barrel's AXIAL resultant, and is
half the barrel's HOOP resultant — because the cylinder's longitudinal
stress state and the sphere's membrane state arise from the same
force-balance mechanics (see `resultants.py` and `membrane.py`
docstrings), while the cylinder's hoop direction carries an additional
factor of 2 that the sphere does not.
"""

import math


def meridional_membrane_resultant(pressure: float, radius: float) -> float:
    """Meridional (local dome "1") membrane resultant: N_m = p*r/2, N/m."""
    _validate(pressure, radius)
    return pressure * radius / 2.0


def circumferential_membrane_resultant(pressure: float, radius: float) -> float:
    """Circumferential (local dome "2") membrane resultant: N_c = p*r/2,
    N/m. Identical in magnitude to `meridional_membrane_resultant` for
    the ideal spherical pressure-only case (equal biaxial loading)."""
    _validate(pressure, radius)
    return pressure * radius / 2.0


def _validate(pressure: float, radius: float) -> None:
    for value, name in ((pressure, "pressure"), (radius, "radius")):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")
