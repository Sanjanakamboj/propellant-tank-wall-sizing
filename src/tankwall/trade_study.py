"""Metallic material trade study — Session 2.

This module evaluates a single, consistent sizing convention across
multiple candidate metallic materials for the same tank geometry and
pressure requirement, so materials can be compared on an apples-to-apples
basis.

Sizing convention (see README.md "Material-trade methodology" for the
full discussion): this session uses the ULTIMATE-AT-BURST basis as the
primary trade convention, because Session 1 already established a
burst-pressure requirement:

    p_size = burst_factor * MEOP           (PressureRequirement.burst_pressure)
    sigma_allow = ultimate_strength / material_design_factor

This is a PRELIMINARY SIZING CONVENTION for a portfolio-level trade
study — it is not a certification rule, and it is not the only valid
convention (a yield-at-operating basis is also supported via the same
function by passing basis="yield" and a sizing pressure computed from
an operating-pressure requirement instead of burst).

The critical rule enforced by this module: the same (pressure basis,
strength basis, material_design_factor) triple must be used for every
candidate in a given trade — never mixed silently across materials.
`evaluate_candidates` enforces this by applying one basis/design_factor
pair, and one sizing pressure, to the whole candidate list in a single
call.
"""

from dataclasses import dataclass

from .applicability import ThinWallCheck, check_thin_wall
from .geometry import CylindricalTankGeometry
from .mass import cylindrical_shell_mass
from .materials import MetallicMaterial
from .sizing import ThicknessResult, allowable_stress_from_material, required_thickness


@dataclass(frozen=True)
class MetallicSizingResult:
    """Structured result of sizing one metallic candidate.

    Attributes:
        material_name: Candidate material name.
        density: Material density, kg/m^3.
        strength_basis: "yield" or "ultimate" — which strength was used.
        design_factor: Material design factor applied to the strength basis.
        sizing_pressure: The differential pressure used for sizing, Pa
            (e.g. burst pressure under the ultimate-at-burst convention).
        allowable_stress: sigma_allow used for sizing, Pa.
        hoop_thickness: Required hoop thickness, m.
        longitudinal_thickness: Required longitudinal thickness, m.
        governing_thickness: max(hoop_thickness, longitudinal_thickness), m.
        governing_direction: "hoop" or "longitudinal".
        thin_wall: Thin-wall applicability check result for the governing
            thickness.
        barrel_mass: Cylindrical barrel shell mass (thin-shell
            approximation), kg. Excludes domes, welds/joints, fittings,
            and local reinforcements.
    """

    material_name: str
    density: float
    strength_basis: str
    design_factor: float
    sizing_pressure: float
    allowable_stress: float
    hoop_thickness: float
    longitudinal_thickness: float
    governing_thickness: float
    governing_direction: str
    thin_wall: ThinWallCheck
    barrel_mass: float


def evaluate_metallic_candidate(
    material: MetallicMaterial,
    geometry: CylindricalTankGeometry,
    sizing_pressure: float,
    strength_basis: str,
    design_factor: float,
) -> MetallicSizingResult:
    """Size one metallic candidate against one explicit, named convention.

    Args:
        material: Candidate metallic material.
        geometry: Cylindrical barrel geometry (radius, length) — the same
            geometry must be used for every candidate in a trade.
        sizing_pressure: Differential pressure to size against, Pa (e.g.
            `pressure_req.burst_pressure` under the ultimate-at-burst
            convention). The same value must be used for every candidate.
        strength_basis: "yield" or "ultimate".
        design_factor: Material design factor (>= 1.0), applied uniformly.
    """
    allowable_stress = allowable_stress_from_material(material, strength_basis, design_factor)

    thickness_result: ThicknessResult = required_thickness(
        pressure=sizing_pressure,
        radius=geometry.internal_radius,
        allowable_stress=allowable_stress,
    )

    thin_wall = check_thin_wall(
        radius=geometry.internal_radius,
        thickness=thickness_result.governing_thickness,
    )

    barrel_mass = cylindrical_shell_mass(
        density=material.density,
        radius=geometry.internal_radius,
        length=geometry.barrel_length,
        thickness=thickness_result.governing_thickness,
    )

    return MetallicSizingResult(
        material_name=material.name,
        density=material.density,
        strength_basis=strength_basis,
        design_factor=design_factor,
        sizing_pressure=sizing_pressure,
        allowable_stress=allowable_stress,
        hoop_thickness=thickness_result.hoop_thickness,
        longitudinal_thickness=thickness_result.longitudinal_thickness,
        governing_thickness=thickness_result.governing_thickness,
        governing_direction=thickness_result.governing_direction,
        thin_wall=thin_wall,
        barrel_mass=barrel_mass,
    )


def evaluate_candidates(
    materials: "list[MetallicMaterial] | tuple[MetallicMaterial, ...]",
    geometry: CylindricalTankGeometry,
    sizing_pressure: float,
    strength_basis: str,
    design_factor: float,
) -> "list[MetallicSizingResult]":
    """Evaluate every candidate material with the SAME sizing_pressure,
    strength_basis, and design_factor — enforcing a single consistent
    convention across the whole trade in one call, so candidates cannot
    silently be sized on different bases.
    """
    return [
        evaluate_metallic_candidate(
            material=material,
            geometry=geometry,
            sizing_pressure=sizing_pressure,
            strength_basis=strength_basis,
            design_factor=design_factor,
        )
        for material in materials
    ]


def specific_structural_index(result: MetallicSizingResult) -> float:
    """rho / sigma_allow — the first-order mass-driver metric for a fixed
    (p, r, L): m ~ rho * p * r * L / sigma_allow, so for fixed p, r, L,
    lower rho/sigma_allow means lower barrel mass. Units: kg/(m*Pa)
    equivalent, i.e. (kg/m^3) / Pa — only meaningful as a RELATIVE
    ranking between candidates sized on the same basis, not an absolute
    physical quantity on its own.
    """
    return result.density / result.allowable_stress
