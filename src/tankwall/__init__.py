"""tankwall — preliminary propellant tank wall sizing mechanics.

Session 1 scope: thin-wall cylindrical membrane stress/thickness mechanics
for metallic tank barrels. See README.md for conventions and assumptions.
"""

from .geometry import CylindricalTankGeometry
from .materials import MetallicMaterial
from .pressures import PressureRequirement
from .membrane import hoop_stress, longitudinal_stress
from .sizing import ThicknessResult, required_thickness, allowable_stress_from_material
from .applicability import ThinWallCheck, check_thin_wall
from .mass import cylindrical_shell_mass, exact_annular_cylinder_mass
from .material_database import AL_2219_T87, TI_6AL_4V, METALLIC_CANDIDATES
from .trade_study import (
    MetallicSizingResult,
    evaluate_metallic_candidate,
    evaluate_candidates,
    specific_structural_index,
)

__all__ = [
    "CylindricalTankGeometry",
    "MetallicMaterial",
    "PressureRequirement",
    "hoop_stress",
    "longitudinal_stress",
    "ThicknessResult",
    "required_thickness",
    "allowable_stress_from_material",
    "ThinWallCheck",
    "check_thin_wall",
    "cylindrical_shell_mass",
    "exact_annular_cylinder_mass",
    "AL_2219_T87",
    "TI_6AL_4V",
    "METALLIC_CANDIDATES",
    "MetallicSizingResult",
    "evaluate_metallic_candidate",
    "evaluate_candidates",
    "specific_structural_index",
]
