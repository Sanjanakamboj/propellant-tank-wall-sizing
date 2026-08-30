"""tankwall — preliminary propellant tank wall sizing mechanics.

Session 1 scope: thin-wall cylindrical membrane stress/thickness mechanics
for metallic tank barrels. Session 2 adds a metallic Al-vs-Ti material
trade on a consistent basis. Session 3 extends the geometry and mass
model to a complete axisymmetric tank: cylindrical barrel + two
hemispherical end domes. Sessions 4-8 add an independent composite CLT
sizing model (see the `tankwall.composite` subpackage). Session 9 combines
the metallic and composite full-pressure-shell results into one common
comparison — see `full_shell_comparison.py`. See README.md for
conventions and assumptions.
"""

from .geometry import CylindricalTankGeometry, HemisphericalDomeTankGeometry
from .materials import MetallicMaterial
from .pressures import PressureRequirement
from .membrane import hoop_stress, longitudinal_stress, spherical_stress
from .sizing import (
    ThicknessResult,
    required_thickness,
    required_spherical_thickness,
    allowable_stress_from_material,
)
from .applicability import ThinWallCheck, check_thin_wall
from .mass import (
    cylindrical_shell_mass,
    exact_annular_cylinder_mass,
    spherical_shell_mass,
    exact_spherical_shell_mass,
)
from .material_database import AL_2219_T87, TI_6AL_4V, METALLIC_CANDIDATES
from .trade_study import (
    MetallicSizingResult,
    evaluate_metallic_candidate,
    evaluate_candidates,
    specific_structural_index,
    DomeSizingResult,
    PressureShellResult,
    evaluate_dome_candidate,
    evaluate_pressure_shell_candidate,
    evaluate_pressure_shell_candidates,
)
from .full_shell_comparison import (
    CompositeFullShellResult,
    ConceptComparisonResult,
    DomeMarginalityCheck,
    build_comparison,
    check_dome_marginality,
    compute_composite_full_shell,
    compute_metallic_full_shell,
)

__all__ = [
    "CylindricalTankGeometry",
    "HemisphericalDomeTankGeometry",
    "MetallicMaterial",
    "PressureRequirement",
    "hoop_stress",
    "longitudinal_stress",
    "spherical_stress",
    "ThicknessResult",
    "required_thickness",
    "required_spherical_thickness",
    "allowable_stress_from_material",
    "ThinWallCheck",
    "check_thin_wall",
    "cylindrical_shell_mass",
    "exact_annular_cylinder_mass",
    "spherical_shell_mass",
    "exact_spherical_shell_mass",
    "AL_2219_T87",
    "TI_6AL_4V",
    "METALLIC_CANDIDATES",
    "MetallicSizingResult",
    "evaluate_metallic_candidate",
    "evaluate_candidates",
    "specific_structural_index",
    "DomeSizingResult",
    "PressureShellResult",
    "evaluate_dome_candidate",
    "evaluate_pressure_shell_candidate",
    "evaluate_pressure_shell_candidates",
    "CompositeFullShellResult",
    "ConceptComparisonResult",
    "DomeMarginalityCheck",
    "build_comparison",
    "check_dome_marginality",
    "compute_composite_full_shell",
    "compute_metallic_full_shell",
]
