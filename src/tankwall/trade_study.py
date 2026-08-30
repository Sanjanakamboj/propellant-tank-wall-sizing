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
from .geometry import CylindricalTankGeometry, HemisphericalDomeTankGeometry
from .mass import cylindrical_shell_mass, spherical_shell_mass
from .materials import MetallicMaterial
from .sizing import (
    ThicknessResult,
    allowable_stress_from_material,
    required_spherical_thickness,
    required_thickness,
)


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


# --- Session 3: hemispherical dome sizing and complete pressure-shell ----


@dataclass(frozen=True)
class DomeSizingResult:
    """Structured result of sizing one hemispherical-dome candidate.

    Uses exactly the same sizing_pressure and allowable_stress as the
    corresponding barrel result — no separate dome safety factor.

    Attributes:
        sizing_pressure: Differential pressure used for sizing, Pa.
        allowable_stress: sigma_allow used for sizing, Pa (same basis as
            the barrel).
        dome_thickness: Required hemispherical-dome thickness, m
            (t_s = p*r / (2*sigma_allow)).
        r_over_t: internal_radius / dome_thickness, dimensionless.
        thin_wall: Thin-wall applicability check for the dome thickness.
        dome_mass: Combined mass of both hemispherical domes (thin-shell
            approximation), kg.
    """

    sizing_pressure: float
    allowable_stress: float
    dome_thickness: float
    r_over_t: float
    thin_wall: ThinWallCheck
    dome_mass: float


@dataclass(frozen=True)
class PressureShellResult:
    """Structured result for a complete idealized pressure shell:
    cylindrical barrel + two hemispherical end domes, for one material.

    Distinguishes the cylindrical-barrel contribution, the dome
    contribution, and the combined total — the Session 2 barrel-only
    result is preserved verbatim as `barrel`, not replaced.

    Attributes:
        material_name: Candidate material name.
        density: Material density, kg/m^3.
        strength_basis: "yield" or "ultimate".
        design_factor: Material design factor applied to the strength basis.
        sizing_pressure: Differential pressure used for sizing, Pa (same
            for barrel and dome).
        allowable_stress: sigma_allow used for sizing, Pa (same for
            barrel and dome).
        barrel: The Session 2 barrel-only sizing result (unchanged model).
        dome: The Session 3 dome sizing result.
        barrel_mass: Cylindrical barrel shell mass, kg (== barrel.barrel_mass).
        dome_mass: Combined mass of both hemispherical domes, kg
            (== dome.dome_mass).
        total_shell_mass: barrel_mass + dome_mass, kg. This is an IDEAL
            PRESSURE-SHELL MASS, not a dry mass: it excludes bosses,
            openings, joints/welds, local reinforcement, supports,
            plumbing, and insulation.
        internal_volume: Total internal tank volume (cylinder + two
            hemispherical ends), m^3.
        shell_mass_per_volume: total_shell_mass / internal_volume, kg/m^3
            of enclosed volume.
    """

    material_name: str
    density: float
    strength_basis: str
    design_factor: float
    sizing_pressure: float
    allowable_stress: float
    barrel: MetallicSizingResult
    dome: DomeSizingResult
    barrel_mass: float
    dome_mass: float
    total_shell_mass: float
    internal_volume: float
    shell_mass_per_volume: float


def evaluate_dome_candidate(
    material: MetallicMaterial,
    geometry: HemisphericalDomeTankGeometry,
    sizing_pressure: float,
    allowable_stress: float,
) -> DomeSizingResult:
    """Size the two hemispherical domes for one material against the
    SAME sizing_pressure and allowable_stress already used for the
    barrel — no separate dome safety factor is introduced.
    """
    dome_thickness = required_spherical_thickness(
        pressure=sizing_pressure,
        radius=geometry.internal_radius,
        allowable_stress=allowable_stress,
    )

    thin_wall = check_thin_wall(radius=geometry.internal_radius, thickness=dome_thickness)

    dome_mass = spherical_shell_mass(
        density=material.density,
        radius=geometry.internal_radius,
        thickness=dome_thickness,
    )

    return DomeSizingResult(
        sizing_pressure=sizing_pressure,
        allowable_stress=allowable_stress,
        dome_thickness=dome_thickness,
        r_over_t=thin_wall.r_over_t,
        thin_wall=thin_wall,
        dome_mass=dome_mass,
    )


def evaluate_pressure_shell_candidate(
    material: MetallicMaterial,
    geometry: HemisphericalDomeTankGeometry,
    sizing_pressure: float,
    strength_basis: str,
    design_factor: float,
) -> PressureShellResult:
    """Size one material's complete idealized pressure shell — cylindrical
    barrel plus two hemispherical end domes — using ONE common
    (sizing_pressure, strength_basis, design_factor), applied identically
    to both the barrel and the dome.
    """
    barrel_geometry = geometry.barrel

    barrel_result = evaluate_metallic_candidate(
        material=material,
        geometry=barrel_geometry,
        sizing_pressure=sizing_pressure,
        strength_basis=strength_basis,
        design_factor=design_factor,
    )

    dome_result = evaluate_dome_candidate(
        material=material,
        geometry=geometry,
        sizing_pressure=sizing_pressure,
        allowable_stress=barrel_result.allowable_stress,
    )

    total_shell_mass = barrel_result.barrel_mass + dome_result.dome_mass
    internal_volume = geometry.internal_volume

    return PressureShellResult(
        material_name=material.name,
        density=material.density,
        strength_basis=strength_basis,
        design_factor=design_factor,
        sizing_pressure=sizing_pressure,
        allowable_stress=barrel_result.allowable_stress,
        barrel=barrel_result,
        dome=dome_result,
        barrel_mass=barrel_result.barrel_mass,
        dome_mass=dome_result.dome_mass,
        total_shell_mass=total_shell_mass,
        internal_volume=internal_volume,
        shell_mass_per_volume=total_shell_mass / internal_volume,
    )


def evaluate_pressure_shell_candidates(
    materials: "list[MetallicMaterial] | tuple[MetallicMaterial, ...]",
    geometry: HemisphericalDomeTankGeometry,
    sizing_pressure: float,
    strength_basis: str,
    design_factor: float,
) -> "list[PressureShellResult]":
    """Evaluate every candidate material's complete pressure shell with
    the SAME sizing_pressure, strength_basis, and design_factor.
    """
    return [
        evaluate_pressure_shell_candidate(
            material=material,
            geometry=geometry,
            sizing_pressure=sizing_pressure,
            strength_basis=strength_basis,
            design_factor=design_factor,
        )
        for material in materials
    ]
