"""Composite cylindrical barrel membrane mechanics — Session 4.

This subpackage is a self-contained Classical Lamination Theory (CLT)
membrane implementation for a composite cylindrical tank barrel under
internal pressure. It is deliberately separate from the metallic
mechanics in the parent `tankwall` package (geometry, materials,
membrane, sizing, mass, applicability, trade_study) — the two share
only high-level concepts (tank geometry, pressure requirement), never
structural equations.

SCOPE: membrane-only. No laminate bending (B/D matrices), no composite
dome/COPV mechanics, no laminate optimization, no buckling, no fatigue,
no cryogenic knockdowns. Those are deferred to later sessions.

ARCHITECTURAL NOTE: this implementation is written and verified
entirely within STM-03 (this repository). It does not import, path-
reference, or depend on any other local/sibling project (e.g. a prior
STM-02 CLT implementation) — it is a clean-room implementation so this
repository remains independently reproducible.

Physical chain implemented here:

    internal pressure
        -> cylindrical membrane resultants (Nx, Ny)      [resultants.py]
        -> laminate mid-plane membrane strains (eps0)     [laminate.py]
        -> ply stresses in material axes                  [ply_stress.py]
        -> first-ply failure index (Maximum Stress)        [failure.py]

See the module docstrings for coordinate/angle conventions (also
documented in README.md "Composite coordinate convention").
"""

from .lamina import CompositeLamina
from .material_database import CARBON_EPOXY_UD
from .resultants import axial_membrane_resultant, hoop_membrane_resultant
from .stiffness import reduced_stiffness_matrix, transformed_stiffness_matrix
from .laminate import Ply, Laminate, extensional_matrix, solve_membrane_strain
from .ply_stress import PlyStressResult, transform_strain_to_material, recover_ply_stresses
from .failure import FailureResult, max_stress_failure_index, max_stress_laminate_failure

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
]
