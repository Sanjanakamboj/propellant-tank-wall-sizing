"""Tank geometry.

Session 1 models the cylindrical barrel section only — no dome geometry
(`CylindricalTankGeometry`). Session 3 adds a complete axisymmetric tank
shape: a cylindrical barrel with two hemispherical end domes of the same
internal radius (`HemisphericalDomeTankGeometry`). Both are barrel-radius
models; the dome tank is explicitly IDEALIZED — hemispherical ends only,
not ellipsoidal or torispherical. All lengths are in meters (SI).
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


@dataclass(frozen=True)
class HemisphericalDomeTankGeometry:
    """Geometry of an idealized complete tank: a cylindrical barrel with
    two hemispherical end domes of the same internal radius as the barrel.

    This composes a `CylindricalTankGeometry` rather than duplicating
    radius/length fields — the barrel radius and length are the single
    source of truth, and all dome/volume/area quantities are derived
    properties.

    IDEALIZATION: hemispherical ends only. This session does not model
    ellipsoidal or torispherical domes, bosses, openings, or joints.

    Attributes:
        barrel: The cylindrical barrel geometry (internal_radius,
            barrel_length). The two hemispherical domes share
            `barrel.internal_radius`.
    """

    barrel: CylindricalTankGeometry

    @property
    def internal_radius(self) -> float:
        """Shared internal radius of the barrel and both hemispherical
        domes, in meters."""
        return self.barrel.internal_radius

    @property
    def barrel_length(self) -> float:
        """Length of the cylindrical barrel section only, in meters."""
        return self.barrel.barrel_length

    @property
    def cylindrical_volume(self) -> float:
        """Internal volume of the cylindrical barrel section only:
        V_c = pi * r^2 * L, in m^3."""
        r = self.internal_radius
        return math.pi * r ** 2 * self.barrel_length

    @property
    def dome_volume(self) -> float:
        """Internal volume of the two hemispherical domes combined
        (= one full sphere): V_d = (4/3) * pi * r^3, in m^3."""
        r = self.internal_radius
        return (4.0 / 3.0) * math.pi * r ** 3

    @property
    def internal_volume(self) -> float:
        """Total internal tank volume:
        V_tank = pi*r^2*L + (4/3)*pi*r^3, in m^3."""
        return self.cylindrical_volume + self.dome_volume

    @property
    def cylindrical_inner_surface_area(self) -> float:
        """Inner surface area of the cylindrical barrel wall (curved
        surface only): A_c = 2*pi*r*L, in m^2."""
        r = self.internal_radius
        return 2.0 * math.pi * r * self.barrel_length

    @property
    def dome_inner_surface_area(self) -> float:
        """Inner surface area of the two hemispherical domes combined
        (= one full sphere): A_d = 4*pi*r^2, in m^2."""
        r = self.internal_radius
        return 4.0 * math.pi * r ** 2

    @property
    def total_inner_surface_area(self) -> float:
        """Total inner surface area of the idealized tank
        (barrel + both domes), in m^2."""
        return self.cylindrical_inner_surface_area + self.dome_inner_surface_area


def _require_positive_finite(value: float, name: str) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite, got {value!r}")
    if value <= 0.0:
        raise ValueError(f"{name} must be positive, got {value!r}")
