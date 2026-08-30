"""Composite cylindrical barrel and hemispherical dome membrane mechanics
— Session 4-8.

This subpackage is a self-contained Classical Lamination Theory (CLT)
membrane implementation for a composite cylindrical tank barrel under
internal pressure. It is deliberately separate from the metallic
mechanics in the parent `tankwall` package (geometry, materials,
membrane, sizing, mass, applicability, trade_study) — the two share
only high-level concepts (tank geometry, pressure requirement), never
structural equations.

SCOPE: membrane-only. No laminate bending (B/D matrices), no composite
dome/COPV mechanics, no buckling, no fatigue, no cryogenic knockdowns.
Those are deferred to later sessions.

ARCHITECTURAL NOTE: this implementation is written and verified
entirely within STM-03 (this repository). It does not import, path-
reference, or depend on any other local/sibling project (e.g. a prior
STM-02 CLT implementation) — it is a clean-room implementation so this
repository remains independently reproducible.

Physical chain implemented here (Session 4):

    internal pressure
        -> cylindrical membrane resultants (Nx, Ny)      [resultants.py]
        -> laminate mid-plane membrane strains (eps0)     [laminate.py]
        -> ply stresses in material axes                  [ply_stress.py]
        -> first-ply failure index (Maximum Stress)        [failure.py]

Session 5 adds a bounded laminate sizing search on top of that
mechanics chain — see `barrel_sizing.py`. Session 6 adds Tsai-Hill and
Tsai-Wu interaction criteria alongside Maximum Stress — see
`failure.py`. Session 7 adds a LOCAL membrane analysis of a composite
hemispherical dome patch, reusing all of the above CLT mechanics
unchanged — see `dome_resultants.py` and `dome_analysis.py`. Session 8
adds a bounded, multi-criterion dome laminate sizing search on top of
that, reusing the barrel's candidate-generation and laminate-building
functions unchanged — see `dome_sizing.py`.

See the module docstrings for coordinate/angle conventions (also
documented in README.md "Composite coordinate convention" and "Dome
local coordinate convention").
"""

from .lamina import CompositeLamina
from .material_database import CARBON_EPOXY_UD
from .resultants import axial_membrane_resultant, hoop_membrane_resultant
from .stiffness import reduced_stiffness_matrix, transformed_stiffness_matrix
from .laminate import Ply, Laminate, extensional_matrix, solve_membrane_strain
from .ply_stress import PlyStressResult, transform_strain_to_material, recover_ply_stresses
from .failure import (
    FailureResult,
    max_stress_failure_index,
    max_stress_laminate_failure,
    TsaiHillResult,
    tsai_hill_failure_index,
    tsai_hill_laminate_failure,
    TsaiWuCoefficients,
    tsai_wu_coefficients,
    TsaiWuResult,
    tsai_wu_failure_index,
    tsai_wu_laminate_failure,
    MultiCriterionFailureResult,
    evaluate_all_criteria_laminate,
)
from .mass import composite_barrel_mass, idealized_dome_shell_mass
from .dome_resultants import circumferential_membrane_resultant, meridional_membrane_resultant
from .dome_analysis import DomeAnalysisResult, analyze_dome_laminate
from .dome_sizing import (
    DOME_MIN_TOTAL_PLIES,
    DOME_MAX_TOTAL_PLIES,
    DomeSizingResult,
    generate_dome_candidates,
    evaluate_dome_candidate,
    select_minimum_mass_multi_criterion_feasible_dome,
)
from .barrel_sizing import (
    ALLOWED_ANGLES_DEG,
    MIN_TOTAL_PLIES,
    MAX_TOTAL_PLIES,
    LaminateComposition,
    BarrelSizingResult,
    build_laminate,
    generate_barrel_candidates,
    evaluate_barrel_candidate,
    select_minimum_mass_feasible,
    select_minimum_mass_multi_criterion_feasible,
)

__all__ = [
    "CompositeLamina",
    "CARBON_EPOXY_UD",
    "axial_membrane_resultant",
    "hoop_membrane_resultant",
    "reduced_stiffness_matrix",
    "transformed_stiffness_matrix",
    "Ply",
    "Laminate",
    "extensional_matrix",
    "solve_membrane_strain",
    "PlyStressResult",
    "transform_strain_to_material",
    "recover_ply_stresses",
    "FailureResult",
    "max_stress_failure_index",
    "max_stress_laminate_failure",
    "TsaiHillResult",
    "tsai_hill_failure_index",
    "tsai_hill_laminate_failure",
    "TsaiWuCoefficients",
    "tsai_wu_coefficients",
    "TsaiWuResult",
    "tsai_wu_failure_index",
    "tsai_wu_laminate_failure",
    "MultiCriterionFailureResult",
    "evaluate_all_criteria_laminate",
    "composite_barrel_mass",
    "idealized_dome_shell_mass",
    "meridional_membrane_resultant",
    "circumferential_membrane_resultant",
    "DomeAnalysisResult",
    "analyze_dome_laminate",
    "DOME_MIN_TOTAL_PLIES",
    "DOME_MAX_TOTAL_PLIES",
    "DomeSizingResult",
    "generate_dome_candidates",
    "evaluate_dome_candidate",
    "select_minimum_mass_multi_criterion_feasible_dome",
    "ALLOWED_ANGLES_DEG",
    "MIN_TOTAL_PLIES",
    "MAX_TOTAL_PLIES",
    "LaminateComposition",
    "BarrelSizingResult",
    "build_laminate",
    "generate_barrel_candidates",
    "evaluate_barrel_candidate",
    "select_minimum_mass_feasible",
    "select_minimum_mass_multi_criterion_feasible",
]
