import math

import pytest

from tankwall.membrane import hoop_stress, spherical_stress


def test_spherical_stress_hand_calc():
    # p=2 MPa, r=0.5 m, t=2 mm -> sigma_s = p*r/(2t) = 2e6*0.5/(2*0.002) = 2.5e8 Pa
    assert spherical_stress(2.0e6, 0.5, 0.002) == pytest.approx(2.5e8)


def test_spherical_stress_is_half_of_hoop_stress_for_same_inputs():
    p, r, t = 1.7e6, 0.63, 0.0025
    assert spherical_stress(p, r, t) == pytest.approx(0.5 * hoop_stress(p, r, t))


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_spherical_stress_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        spherical_stress(bad, 0.5, 0.002)
    with pytest.raises(ValueError):
        spherical_stress(1.0e6, bad, 0.002)
    with pytest.raises(ValueError):
        spherical_stress(1.0e6, 0.5, bad)
