"""Full idealized pressure-shell material comparison — Session 9.

Combines the independently verified Session 2-3 metallic barrel+dome
results and the independently verified Session 5-8 composite barrel+dome
sizing results into ONE consistent, common-basis comparison.

COMMON BASIS: every concept is evaluated against the SAME tank geometry
(`TANK_GEOMETRY`: radius, barrel length, hemispherical domes at the
same radius), the SAME pressure requirement (`PRESSURE_REQ`: MEOP,
burst factor, burst pressure), and reports mass against the SAME
internal-volume definition (`TANK_GEOMETRY.internal_volume`).

DIFFERENT CONSTITUTIVE/FAILURE MODELS, SAME EXTERNAL REQUIREMENT: the
metallic concepts are sized with the Session 2-3 ultimate-at-burst
thin-wall membrane convention (`trade_study.evaluate_pressure_shell_candidate`);
the composite concept is sized with the Session 5-8 multi-criterion
(Maximum Stress AND Tsai-Hill AND Tsai-Wu) first-ply CLT sizing search.
This is NOT an identical certification basis across concepts — it is a
consistent EXTERNAL requirement (geometry + pressure) evaluated through
each concept's own already-verified sizing method. No numbers from
prior sessions are hard-coded here: every mass below is RECOMPUTED
through the existing, unchanged APIs (see `tests/test_full_shell_comparison.py`
for the regression checks against the documented Session 3/6/8 values).

The composite barrel and composite domes are INDEPENDENTLY sized
structural regions — they are NOT assumed to share a laminate. Each
retains its own stacking sequence, thickness, and governing failure
indices (see `CompositeFullShellResult`).

SCOPE: this is an IDEALIZED PRESSURE-SHELL comparison, not a complete
propellant-tank dry-mass comparison. It excludes: metallic/composite
joints, bosses/openings, plumbing interfaces, supports, a composite
liner (if required), polar buildup, winding overlap, local
reinforcement, dome-cylinder transition structure, buckling, fatigue,
cryogenic effects, and manufacturing knockdowns. These omissions may
affect the three concepts differently, so the ranking here is
preliminary, not a final flight-hardware conclusion.
"""

from dataclasses import dataclass

from .composite import CARBON_EPOXY_UD
from .composite.barrel_sizing import (
    MAX_TOTAL_PLIES,
    MIN_TOTAL_PLIES,
    BarrelSizingResult,
    evaluate_barrel_candidate,
    generate_barrel_candidates,
    select_minimum_mass_multi_criterion_feasible,
)
from .composite.dome_sizing import (
    DOME_MAX_TOTAL_PLIES,
    DOME_MIN_TOTAL_PLIES,
    DomeSizingResult,
    evaluate_dome_candidate,
    generate_dome_candidates,
    select_minimum_mass_multi_criterion_feasible_dome,
)
from .geometry import CylindricalTankGeometry, HemisphericalDomeTankGeometry
from .material_database import AL_2219_T87, TI_6AL_4V
from .pressures import PressureRequirement
from .trade_study import PressureShellResult, evaluate_pressure_shell_candidate

# --- Common comparison basis: IDENTICAL for every concept -------------------

BARREL_GEOMETRY = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)
TANK_GEOMETRY = HemisphericalDomeTankGeometry(barrel=BARREL_GEOMETRY)
PRESSURE_REQ = PressureRequirement(meop=2.0e6, proof_factor=1.25, burst_factor=1.5)

METALLIC_STRENGTH_BASIS = "ultimate"
METALLIC_DESIGN_FACTOR = 1.0


@dataclass(frozen=True)
class CompositeFullShellResult:
    """Combined composite pressure-shell result from two INDEPENDENTLY
    sized structural regions (barrel and domes do not share a layup).

    Attributes:
        barrel: The multi-criterion-feasible minimum-mass barrel result
            (Session 5-6, recomputed here).
        dome: The multi-criterion-feasible minimum-mass dome result
            (Session 8, recomputed here).
        total_mass: barrel.barrel_mass + dome.dome_mass, kg.
        barrel_mass_fraction: barrel.barrel_mass / total_mass.
        dome_mass_fraction: dome.dome_mass / total_mass.
    """

    barrel: BarrelSizingResult
    dome: DomeSizingResult
    total_mass: float
    barrel_mass_fraction: float
    dome_mass_fraction: float


@dataclass(frozen=True)
class ConceptComparisonResult:
    """One row of the common cross-concept full-pressure-shell comparison.

    Attributes:
        concept_name: Material/concept identifier.
        barrel_mass: Barrel contribution, kg.
        dome_mass: Combined dome contribution, kg.
        total_mass: barrel_mass + dome_mass, kg.
        barrel_mass_fraction: barrel_mass / total_mass.
        dome_mass_fraction: dome_mass / total_mass.
        internal_volume: Tank internal volume, m^3 (identical across
            all concepts — same geometry).
        shell_mass_per_volume: total_mass / internal_volume, kg/m^3.
        relative_mass_vs_lightest: total_mass minus the lightest
            concept's total_mass, kg (0.0 for the lightest concept).
        metallic_result: The full `PressureShellResult` for a metallic
            concept, or None for the composite concept.
        composite_result: The full `CompositeFullShellResult` for the
            composite concept, or None for a metallic concept.
    """

    concept_name: str
    barrel_mass: float
    dome_mass: float
    total_mass: float
    barrel_mass_fraction: float
    dome_mass_fraction: float
    internal_volume: float
    shell_mass_per_volume: float
    relative_mass_vs_lightest: float
    metallic_result: "PressureShellResult | None" = None
    composite_result: "CompositeFullShellResult | None" = None


def compute_metallic_full_shell(material) -> PressureShellResult:
    """Recompute a metallic concept's full pressure-shell result via the
    unchanged Session 2-3 ultimate-at-burst sizing convention."""
    return evaluate_pressure_shell_candidate(
        material,
        TANK_GEOMETRY,
        PRESSURE_REQ.burst_pressure,
        METALLIC_STRENGTH_BASIS,
        METALLIC_DESIGN_FACTOR,
    )


def compute_composite_full_shell() -> CompositeFullShellResult:
    """Recompute the composite concept's full pressure-shell result by
    rerunning the unchanged Session 5-6 barrel search and Session 8 dome
    search against the common geometry/pressure basis, then combining
    their independently selected results.
    """
    radius = TANK_GEOMETRY.internal_radius
    length = TANK_GEOMETRY.barrel_length
    pressure = PRESSURE_REQ.burst_pressure

    barrel_candidates = generate_barrel_candidates(MIN_TOTAL_PLIES, MAX_TOTAL_PLIES)
    barrel_results = [
        evaluate_barrel_candidate(CARBON_EPOXY_UD, c, radius, length, pressure)
        for c in barrel_candidates
    ]
    barrel_winner = select_minimum_mass_multi_criterion_feasible(barrel_results)
    if barrel_winner is None:
        raise ValueError("No multi-criterion-feasible composite barrel candidate found.")

    dome_candidates = generate_dome_candidates(DOME_MIN_TOTAL_PLIES, DOME_MAX_TOTAL_PLIES)
    dome_results = [
        evaluate_dome_candidate(CARBON_EPOXY_UD, c, radius, pressure) for c in dome_candidates
    ]
    dome_winner = select_minimum_mass_multi_criterion_feasible_dome(dome_results)
    if dome_winner is None:
        raise ValueError("No multi-criterion-feasible composite dome candidate found.")

    total_mass = barrel_winner.barrel_mass + dome_winner.dome_mass

    return CompositeFullShellResult(
        barrel=barrel_winner,
        dome=dome_winner,
        total_mass=total_mass,
        barrel_mass_fraction=barrel_winner.barrel_mass / total_mass,
        dome_mass_fraction=dome_winner.dome_mass / total_mass,
    )


def build_comparison() -> "list[ConceptComparisonResult]":
    """Build the full three-concept comparison: Al 2219-T87, Ti-6Al-4V,
    and the composite (independently sized barrel + domes). Deterministic
    — repeated calls return identical results.
    """
    al = compute_metallic_full_shell(AL_2219_T87)
    ti = compute_metallic_full_shell(TI_6AL_4V)
    composite = compute_composite_full_shell()

    internal_volume = TANK_GEOMETRY.internal_volume  # identical for all concepts

    raw_rows = [
        ("Al 2219-T87", al.barrel_mass, al.dome_mass, al.total_shell_mass, al, None),
        ("Ti-6Al-4V", ti.barrel_mass, ti.dome_mass, ti.total_shell_mass, ti, None),
        (
            "Composite (carbon/epoxy UD)",
            composite.barrel.barrel_mass,
            composite.dome.dome_mass,
            composite.total_mass,
            None,
            composite,
        ),
    ]

    lightest_mass = min(row[3] for row in raw_rows)

    return [
        ConceptComparisonResult(
            concept_name=name,
            barrel_mass=barrel_mass,
            dome_mass=dome_mass,
            total_mass=total_mass,
            barrel_mass_fraction=barrel_mass / total_mass,
            dome_mass_fraction=dome_mass / total_mass,
            internal_volume=internal_volume,
            shell_mass_per_volume=total_mass / internal_volume,
            relative_mass_vs_lightest=total_mass - lightest_mass,
            metallic_result=metallic_result,
            composite_result=composite_result,
        )
        for name, barrel_mass, dome_mass, total_mass, metallic_result, composite_result in raw_rows
    ]


@dataclass(frozen=True)
class DomeMarginalityCheck:
    """A robustness/reporting observation around the selected composite
    dome candidate — NOT a redesign. Identifies the next-heavier
    multi-criterion-feasible candidate in the SAME search results, so
    the cost of moving away from the near-boundary-active selected
    design can be seen. Does not replace the selected optimum.

    Attributes:
        selected: The selected (minimum-mass) dome result.
        next_heavier: The next-heavier multi-criterion-feasible
            candidate, or None if no such candidate exists in the
            searched range.
    """

    selected: DomeSizingResult
    next_heavier: "DomeSizingResult | None"


def check_dome_marginality(dome_results: "list[DomeSizingResult]", selected: DomeSizingResult) -> DomeMarginalityCheck:
    """Identify the next-heavier multi-criterion-feasible dome candidate
    relative to `selected`, from the SAME search results (no new search
    is performed). Returns `next_heavier=None` if none exists — this is
    reported honestly rather than inventing a candidate.
    """
    heavier_feasible = [
        r
        for r in dome_results
        if r.is_multi_criterion_feasible and r.dome_mass > selected.dome_mass
    ]
    next_heavier = min(heavier_feasible, key=lambda r: r.dome_mass) if heavier_feasible else None
    return DomeMarginalityCheck(selected=selected, next_heavier=next_heavier)
