"""tankwall — preliminary propellant tank wall sizing mechanics.

Session 1 scope: thin-wall cylindrical membrane stress/thickness mechanics
for metallic tank barrels. See README.md for conventions and assumptions.
"""

from .geometry import CylindricalTankGeometry
from .materials import MetallicMaterial
from .pressures import PressureRequirement
from .membrane import hoop_stress, longitudinal_stress
from .sizing import ThicknessResult, required_thickness
from .applicability import ThinWallCheck, check_thin_wall

__all__ = [
    "CylindricalTankGeometry",
    "MetallicMaterial",
    "PressureRequirement",
    "hoop_stress",
    "longitudinal_stress",
    "ThicknessResult",
    "required_thickness",
    "ThinWallCheck",
    "check_thin_wall",
]
