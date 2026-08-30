"""Orthotropic composite lamina (single-ply material) representation.

Coordinate convention (see package docstring / README.md "Composite
coordinate convention" for the full statement):

    material 1 = fiber direction
    material 2 = in-plane transverse direction

All properties are stored in SI units:

    E1, E2, G12         Pa
    nu12                dimensionless (major Poisson's ratio; nu21 is
                         derived, not stored — see stiffness.py)
    density             kg/m^3
    ply_thickness       m
    Xt, Xc, Yt, Yc, S   Pa (all strengths stored as POSITIVE magnitudes,
                         regardless of whether they resist tension or
                         compression)

LABELING: unless a lamina is explicitly constructed with a sourced,
traceable dataset, treat its properties as illustrative/representative
figures only — consistent with the metallic material labeling
convention established in Sessions 1-2 (`materials.py`,
`material_database.py`).
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class CompositeLamina:
    """A single orthotropic composite ply material.

    Attributes:
        name: Material identifier, e.g. "Carbon/epoxy (illustrative)".
        E1: Fiber-direction (material 1) Young's modulus, Pa.
        E2: Transverse (material 2) Young's modulus, Pa.
        G12: In-plane shear modulus, Pa.
        nu12: Major Poisson's ratio (loading along 1, strain in 2).
        density: Ply density, kg/m^3.
        ply_thickness: Cured single-ply thickness, m.
        Xt: Fiber-direction tensile strength, Pa (positive magnitude).
        Xc: Fiber-direction compressive strength, Pa (positive magnitude).
        Yt: Transverse tensile strength, Pa (positive magnitude).
        Yc: Transverse compressive strength, Pa (positive magnitude).
        S: In-plane shear strength, Pa (positive magnitude).
    """

    name: str
    E1: float
    E2: float
    G12: float
    nu12: float
    density: float
    ply_thickness: float
    Xt: float
    Xc: float
    Yt: float
    Yc: float
    S: float

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("name must be a non-empty string")
        for value, field_name in (
            (self.E1, "E1"),
            (self.E2, "E2"),
            (self.G12, "G12"),
            (self.nu12, "nu12"),
            (self.density, "density"),
            (self.ply_thickness, "ply_thickness"),
            (self.Xt, "Xt"),
            (self.Xc, "Xc"),
            (self.Yt, "Yt"),
            (self.Yc, "Yc"),
            (self.S, "S"),
        ):
            _require_positive_finite(value, field_name)
        if self.nu12 >= 1.0:
            raise ValueError(f"nu12 must be < 1.0 for a physically valid lamina, got {self.nu12!r}")

    @property
    def nu21(self) -> float:
        """Minor Poisson's ratio, derived from reciprocity:
        nu21 = nu12 * E2 / E1."""
        return self.nu12 * self.E2 / self.E1


def _require_positive_finite(value: float, name: str) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite, got {value!r}")
    if value <= 0.0:
        raise ValueError(f"{name} must be positive, got {value!r}")
