"""Local CLT membrane analysis of a laminated composite hemispherical
dome patch — Session 7.

## Dome local coordinate convention

The hemispherical dome surface is curved, but this PRELIMINARY model
treats each local surface patch through membrane resultants evaluated
in its own flat tangent plane — it does NOT solve the full spatially
varying filament-orientation problem over the dome surface (see
"Modeling limitations" below).

At any point on the dome, two local shell directions are defined:

    local "1" = MERIDIONAL direction   (along a great-circle arc from
                pole to equator)
    local "2" = CIRCUMFERENTIAL/HOOP direction (around a parallel of
                latitude)

These map ONTO THE SAME laminate x-y axes already used by the
cylindrical-barrel CLT code (`laminate.py`, `stiffness.py`,
`ply_stress.py`):

    laminate x  <->  meridional direction   (N_m plays the role of Nx)
    laminate y  <->  circumferential direction (N_c plays the role of Ny)

Ply angle theta keeps the SAME sign convention as the barrel (measured
from local x toward local y — i.e. from meridional toward
circumferential). No new stress/strain vector ordering, transformation,
or stiffness code is introduced for the dome: the exact same `Q`,
`Qbar`, laminate `A` matrix, `solve_membrane_strain`, ply stress
recovery, and failure criteria are reused verbatim (see
`dome_resultants.py` for the only dome-specific pieces: the spherical
membrane resultants themselves).

## Modeling limitations (READ BEFORE using this for sizing)

This is a LOCAL, single-patch membrane model. It does NOT model:

    - geodesic filament paths (real filament winding follows geodesic
      or non-geodesic paths that change fiber angle continuously over
      the dome surface — this model assumes one fixed ply angle per
      ply, uniform over the whole patch),
    - changing fiber angles over the dome surface,
    - thickness build-up near polar openings (a real filament-wound
      dome is thicker near the polar boss due to fiber turnaround),
    - bosses / polar openings,
    - winding-process constraints (minimum turnaround radius, etc.),
    - liner or load-sharing effects,
    - local bending (this model is membrane-only, same as the barrel),
    - dome-to-cylinder junction discontinuity effects.

This model is a preliminary STRUCTURAL COMPARISON LAYER only — useful
for understanding how the dome's equal-biaxial pressure loading
interacts with laminate orientation, relative to the barrel's
hoop-dominated loading. It is NOT a sizing or optimization tool in
this session.
"""

from dataclasses import dataclass

from .dome_resultants import circumferential_membrane_resultant, meridional_membrane_resultant
from .failure import FailureResult, MultiCriterionFailureResult, TsaiHillResult, TsaiWuResult, evaluate_all_criteria_laminate
from .laminate import Laminate, extensional_matrix, solve_membrane_strain
from .ply_stress import recover_ply_stresses


@dataclass(frozen=True)
class DomeAnalysisResult:
    """Result of a local CLT membrane analysis of one dome laminate.

    Attributes:
        stacking_sequence: The full, ordered ply-angle sequence, degrees.
        ply_count: Total ply count.
        laminate_thickness: Total laminate thickness, m.
        Nm: Meridional membrane resultant used, N/m.
        Nc: Circumferential membrane resultant used, N/m.
        eps0: Local membrane strain (eps_meridional, eps_circumferential,
            gamma) — same vector ordering as the barrel's eps0.
        max_stress: Governing (maximum failure_index) Maximum Stress result.
        tsai_hill: Governing Tsai-Hill result.
        tsai_wu: Governing Tsai-Wu result.
    """

    stacking_sequence: "tuple[float, ...]"
    ply_count: int
    laminate_thickness: float
    Nm: float
    Nc: float
    eps0: "tuple[float, float, float]"
    max_stress: FailureResult
    tsai_hill: TsaiHillResult
    tsai_wu: TsaiWuResult


def analyze_dome_laminate(
    laminate: Laminate,
    pressure: float,
    radius: float,
    F12: "float | None" = None,
) -> DomeAnalysisResult:
    """Analyze one fixed dome laminate under the spherical membrane
    resultants for the given pressure and radius.

    Solves N = A @ eps0 with N = [Nm, Nc, 0]^T using the SAME
    `extensional_matrix` / `solve_membrane_strain` / `recover_ply_stresses`
    / failure-criteria functions used for the cylindrical barrel — no
    dome-specific CLT code is introduced. This is a local, membrane-only
    analysis (no bending/curvature) — see module docstring for the full
    list of modeling limitations.
    """
    Nm = meridional_membrane_resultant(pressure, radius)
    Nc = circumferential_membrane_resultant(pressure, radius)

    A = extensional_matrix(laminate)
    eps0 = solve_membrane_strain(A, [Nm, Nc, 0.0])

    ply_results = recover_ply_stresses(laminate, eps0)
    bundled: MultiCriterionFailureResult = evaluate_all_criteria_laminate(laminate, ply_results, F12)

    return DomeAnalysisResult(
        stacking_sequence=laminate.stacking_sequence,
        ply_count=laminate.ply_count,
        laminate_thickness=laminate.total_thickness,
        Nm=Nm,
        Nc=Nc,
        eps0=(float(eps0[0]), float(eps0[1]), float(eps0[2])),
        max_stress=bundled.max_stress,
        tsai_hill=bundled.tsai_hill,
        tsai_wu=bundled.tsai_wu,
    )
