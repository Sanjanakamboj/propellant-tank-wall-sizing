"""Cylindrical tank barrel geometry.

Session 1 models the cylindrical barrel section only — no dome geometry.
All lengths are in meters (SI).
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class CylindricalTankGeometry:
    """Geometry of a thin-walled cylindrical tank barrel.

    Attributes:
        internal_radius: Internal radius of the cylindrical barrel, in meters.
            This is the radius to the inside surface of the wall, which is
            the radius used in thin-wall membrane stress equations (the
            mid-wall radius is a common refinement but is not used here —
            for a thin wall the difference is second-order).
        barrel_length: Length of the cylindrical barrel (straight section
            only, excluding domes/end caps), in meters.
    """

    internal_radius: float
    barrel_length: float

    def __post_init__(self) -> None:
        _require_positive_finite(self.internal_radius, "internal_radius")
        _require_positive_finite(self.barrel_length, "barrel_length")

    @property
    def internal_diameter(self) -> float:
        """Derived internal diameter, in meters."""
        return 2.0 * self.internal_radius


def _require_positive_finite(value: float, name: str) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite, got {value!r}")
    if value <= 0.0:
        raise ValueError(f"{name} must be positive, got {value!r}")
