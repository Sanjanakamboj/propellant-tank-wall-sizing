import math

import pytest

from tankwall.geometry import CylindricalTankGeometry


def test_diameter_is_derived_from_radius():
    geo = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.2)
    assert geo.internal_diameter == pytest.approx(1.0)


@pytest.mark.parametrize("radius", [0.0, -1.0, math.inf, math.nan])
def test_rejects_invalid_radius(radius):
    with pytest.raises(ValueError):
        CylindricalTankGeometry(internal_radius=radius, barrel_length=1.0)


@pytest.mark.parametrize("length", [0.0, -1.0, math.inf, math.nan])
def test_rejects_invalid_length(length):
    with pytest.raises(ValueError):
        CylindricalTankGeometry(internal_radius=0.5, barrel_length=length)
