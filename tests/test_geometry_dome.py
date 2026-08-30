import math

import pytest

from tankwall.geometry import CylindricalTankGeometry, HemisphericalDomeTankGeometry


def _tank(r=0.5, L=1.5):
    return HemisphericalDomeTankGeometry(barrel=CylindricalTankGeometry(internal_radius=r, barrel_length=L))


def test_internal_radius_and_length_delegate_to_barrel():
    tank = _tank(r=0.5, L=1.5)
    assert tank.internal_radius == pytest.approx(0.5)
    assert tank.barrel_length == pytest.approx(1.5)


def test_cylindrical_volume_independent_of_dome():
    r, L = 0.5, 1.5
    tank = _tank(r, L)
    assert tank.cylindrical_volume == pytest.approx(math.pi * r ** 2 * L)


def test_dome_volume_equals_full_sphere():
    r = 0.5
    tank = _tank(r, 1.5)
    assert tank.dome_volume == pytest.approx((4.0 / 3.0) * math.pi * r ** 3)


def test_total_internal_volume_is_cylinder_plus_sphere():
    r, L = 0.5, 1.5
    tank = _tank(r, L)
    expected = math.pi * r ** 2 * L + (4.0 / 3.0) * math.pi * r ** 3
    assert tank.internal_volume == pytest.approx(expected)
    assert tank.internal_volume == pytest.approx(tank.cylindrical_volume + tank.dome_volume)


def test_dome_inner_surface_area_equals_sphere_area():
    r = 0.5
    tank = _tank(r, 1.5)
    assert tank.dome_inner_surface_area == pytest.approx(4.0 * math.pi * r ** 2)


def test_cylindrical_inner_surface_area():
    r, L = 0.5, 1.5
    tank = _tank(r, L)
    assert tank.cylindrical_inner_surface_area == pytest.approx(2.0 * math.pi * r * L)


def test_total_inner_surface_area_is_sum():
    tank = _tank()
    assert tank.total_inner_surface_area == pytest.approx(
        tank.cylindrical_inner_surface_area + tank.dome_inner_surface_area
    )
