import math

import pytest

from tankwall.membrane import spherical_stress
from tankwall.sizing import required_spherical_thickness, required_thickness


def test_dome_thickness_inversion_recovers_known_thickness():
    p, r, t_known = 2.0e6, 0.5, 0.0009
    sigma = spherical_stress(p, r, t_known)
    t_recovered = required_spherical_thickness(pressure=p, radius=r, allowable_stress=sigma)
    assert t_recovered == pytest.approx(t_known)


def test_dome_thickness_is_half_of_barrel_hoop_thickness_same_inputs():
    p, r, sigma_allow = 3.0e6, 0.5, 4.2e8
    t_dome = required_spherical_thickness(pressure=p, radius=r, allowable_stress=sigma_allow)
    t_barrel = required_thickness(pressure=p, radius=r, allowable_stress=sigma_allow)
    assert t_dome == pytest.approx(0.5 * t_barrel.hoop_thickness)


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_required_spherical_thickness_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        required_spherical_thickness(pressure=bad, radius=0.5, allowable_stress=3.0e8)
    with pytest.raises(ValueError):
        required_spherical_thickness(pressure=1.0e6, radius=bad, allowable_stress=3.0e8)
    with pytest.raises(ValueError):
        required_spherical_thickness(pressure=1.0e6, radius=0.5, allowable_stress=bad)


def test_dome_thickness_scales_linearly_with_pressure():
    base = required_spherical_thickness(pressure=1.0e6, radius=0.5, allowable_stress=3.0e8)
    doubled = required_spherical_thickness(pressure=2.0e6, radius=0.5, allowable_stress=3.0e8)
    assert doubled == pytest.approx(2.0 * base)
