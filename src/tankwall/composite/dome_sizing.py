"""Composite hemispherical dome laminate sizing search — Session 8.

Uses the verified Session 7 local dome membrane mechanics (unchanged)
to search a BOUNDED, CONTROLLED laminate design space for the SAME
tank radius and burst pressure established in Sessions 1-7, and
selects the minimum-mass laminate that satisfies ALL THREE failure
criteria (Maximum Stress AND Tsai-Hill AND Tsai-Wu).

CANDIDATE GENERATION IS REUSED, NOT DUPLICATED: the design-space
enumeration itself (`barrel_sizing.generate_barrel_candidates`) is not
barrel-specific — it only encodes allowed angles, symmetry, balance,
and ply-count bounds, none of which depend on what load is later
applied. `generate_dome_candidates` calls it directly with a
dome-appropriate ply-count range. `build_laminate` (composition ->
Laminate) is reused unchanged as well. Only the LOAD APPLIED during
evaluation differs (dome membrane resultants via `dome_analysis.py`,
vs. the barrel's `Nx`/`Ny`).

PLY-COUNT RANGE: the Session 7 sanity case showed an 8-ply quasi-
isotropic dome laminate (1.0 mm) failing badly (FI_MS=2.5, FI_TH=7.0,
FI_TW=3.0) under Nm=Nc=750,000 N/m. Rather than assume the barrel's
[8, 40] range applies unchanged, this range was chosen empirically:
an initial, deliberately narrower range of [8, 20] plies was tried
first and produced ZERO multi-criterion-feasible candidates (0 of 148),
so the upper bound was revised upward — NOT silently, but by inspecting
where feasibility actually starts. [8, 24] was found to contain the
first feasible candidates (15 of 239) and, critically, the SAME
minimum-mass winner as wider ranges up to 40 plies (confirmed
empirically before finalizing this range) — so [8, 24] already
contains the true minimum-mass candidate and is kept small and
transparent rather than padded further. See README.md "Composite dome
sizing" for the full narrative.

PERMUTATION EQUIVALENCE FOR THE DOME: A_ij = sum_k Qbar_ij^(k) * t_k is
a THICKNESS-WEIGHTED SUM independent of ply order — this holds
regardless of which membrane resultants are later solved against, so
the same composition-based enumeration used for the barrel is valid
here too. This is NOT simply assumed by analogy: it is verified
explicitly, under the DOME load state, in
tests/test_composite_dome_sizing.py (two differently-ordered,
same-composition dome laminates are checked to produce identical A,
membrane strain, and all three governing FIs).

ORIENTATION INVARIANCE CAVEAT: because Nm = Nc (equal biaxial dome
loading), some laminate families exhibit an EXACT invariance of
per-ply stress state to ply angle — but only when the laminate's own
extensional response is itself isotropic in-plane (A11 == A22, e.g. an
all-+-45 composition, or an EQUAL-thickness 0/90 mix). This is NOT true
in general: an unequal 0-vs-90 mix (e.g. more 0 deg than 90 deg plies)
breaks A11 == A22 and produces angle-dependent per-ply stresses even
under equal-biaxial loading. See README.md "Orientation sensitivity of
the dome design" for the full numerical demonstration and the
mathematical reason.
"""

from dataclasses import dataclass

from .barrel_sizing import LaminateComposition, build_laminate, generate_barrel_candidates
from .dome_analysis import DomeAnalysisResult, analyze_dome_laminate
from .lamina import CompositeLamina
from .mass import idealized_dome_shell_mass

# Empirically justified range (see module docstring and README.md
# "Composite dome sizing"): [8, 20] was tried first and found ZERO
# feasible candidates; revised to [8, 24], which contains the first
# feasible candidates AND the same minimum-mass winner as much wider
# ranges (confirmed up to 40 plies) -- kept small and transparent.
DOME_MIN_TOTAL_PLIES = 8
DOME_MAX_TOTAL_PLIES = 24


def generate_dome_candidates(
    min_total_plies: int = DOME_MIN_TOTAL_PLIES,
    max_total_plies: int = DOME_MAX_TOTAL_PLIES,
) -> "list[LaminateComposition]":
    """Generate the dome design space by reusing the generic,
    composition-based enumeration already verified for the barrel
    (`barrel_sizing.generate_barrel_candidates`) — the enumeration
    logic itself does not depend on which load is later applied.
    """
    return generate_barrel_candidates(min_total_plies, max_total_plies)


@dataclass(frozen=True)
class DomeSizingResult:
    """Result of evaluating one dome laminate composition.

    Attributes:
        composition: The laminate composition evaluated.
        analysis: The full `DomeAnalysisResult` (stacking sequence, ply
            count, thickness, Nm/Nc, eps0, and all three governing
            failure results) — recorded even for infeasible candidates.
        dome_mass: Idealized combined mass of both hemispherical domes
            (thin-shell, single-material), kg. This EXCLUDES liner,
            bosses, polar buildup, winding overlap, and junction
            reinforcement — it is an idealized composite dome SHELL
            mass, not a complete COPV dome mass.
        is_multi_criterion_feasible: True only if Maximum Stress AND
            Tsai-Hill AND Tsai-Wu are all feasible (FI < 1).
    """

    composition: LaminateComposition
    analysis: DomeAnalysisResult
    dome_mass: float
    is_multi_criterion_feasible: bool


def evaluate_dome_candidate(
    material: CompositeLamina,
    composition: LaminateComposition,
    radius: float,
    pressure: float,
    F12: "float | None" = None,
) -> DomeSizingResult:
    """Evaluate one dome composition: build the laminate, run the local
    dome membrane analysis (Session 7, unchanged), and compute the
    idealized dome shell mass.

    All three failure indices and their governing plies are recorded
    regardless of whether the candidate turns out feasible under any
    given criterion.
    """
    laminate = build_laminate(material, composition)
    analysis = analyze_dome_laminate(laminate, pressure, radius, F12)
    mass = idealized_dome_shell_mass(laminate, radius)

    is_multi_criterion_feasible = (
        analysis.max_stress.failure_index < 1.0
        and analysis.tsai_hill.failure_index < 1.0
        and analysis.tsai_wu.failure_index < 1.0
    )

    return DomeSizingResult(
        composition=composition,
        analysis=analysis,
        dome_mass=mass,
        is_multi_criterion_feasible=is_multi_criterion_feasible,
    )


def select_minimum_mass_multi_criterion_feasible_dome(
    results: "list[DomeSizingResult]",
) -> "DomeSizingResult | None":
    """Select the minimum-mass candidate that passes ALL THREE criteria.

    Deterministic tie-break (applied only when dome masses tie exactly):
        1. lowest MAXIMUM of the three failure indices
           (max(FI_MS, FI_TH, FI_TW)),
        2. then lowest Tsai-Wu failure index,
        3. then lexicographic composition ordering (half_n0, half_n45, half_n90).

    Returns None if no candidate passes all three criteria.
    """
    feasible = [r for r in results if r.is_multi_criterion_feasible]
    if not feasible:
        return None

    def tie_break_key(r: DomeSizingResult):
        a = r.analysis
        worst_fi = max(a.max_stress.failure_index, a.tsai_hill.failure_index, a.tsai_wu.failure_index)
        return (
            r.dome_mass,
            worst_fi,
            a.tsai_wu.failure_index,
            r.composition.sort_key,
        )

    return min(feasible, key=tie_break_key)
