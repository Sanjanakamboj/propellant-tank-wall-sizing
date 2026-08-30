"""Metallic material representation.

Session 1 provides only the container for material properties plus
validation. It does not provide a material database — property values
used anywhere in this session (tests, sanity case) are illustrative
round numbers for numerical-sanity purposes only, not sourced aerospace
allowables. A real material database with traceable sources belongs to
a later session (metallic vs. composite trade study).

Units (SI):
    density              kg/m^3
    yield_strength       Pa
    ultimate_strength    Pa
    youngs_modulus       Pa
    poisson_ratio        dimensionless
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class MetallicMaterial:
    """A metallic structural material.

    Attributes:
        name: Material identifier, e.g. "Al-2219-T87 (illustrative)".
        density: Mass density, kg/m^3.
        yield_strength: 0.2% offset yield strength, Pa.
        ultimate_strength: Ultimate tensile strength, Pa.
        youngs_modulus: Young's modulus, Pa.
        poisson_ratio: Poisson's ratio, dimensionless (0 < nu < 0.5 for
            physically reasonable isotropic metals).
    """

    name: str
    density: float
    yield_strength: float
    ultimate_strength: float
    youngs_modulus: float
    poisson_ratio: float

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("name must be a non-empty string")
        _require_positive_finite(self.density, "density")
        _require_positive_finite(self.yield_strength, "yield_strength")
        _require_positive_finite(self.ultimate_strength, "ultimate_strength")
        _require_positive_finite(self.youngs_modulus, "youngs_modulus")
        _require_positive_finite(self.poisson_ratio, "poisson_ratio")
        if self.poisson_ratio >= 0.5:
            raise ValueError(
                f"poisson_ratio must be < 0.5 for an isotropic metal, "
                f"got {self.poisson_ratio!r}"
            )
        if self.ultimate_strength < self.yield_strength:
            raise ValueError(
                "ultimate_strength must be >= yield_strength "
                f"(got ultimate={self.ultimate_strength!r}, "
                f"yield={self.yield_strength!r})"
            )


def _require_positive_finite(value: float, name: str) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite, got {value!r}")
    if value <= 0.0:
        raise ValueError(f"{name} must be positive, got {value!r}")
