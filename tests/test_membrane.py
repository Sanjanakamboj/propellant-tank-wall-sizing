import math

import pytest

from tankwall.membrane import hoop_stress, longitudinal_stress


def test_hoop_stress_hand_calc():
    # p = 2 MPa, r = 0.5 m, t = 2 mm -> sigma_h = p*r/t = 2e6*0.5/0.002 = 5e8 Pa
    assert hoop_stress(2.0e6, 0.5, 0.002) == pytest.approx(5.0e8)


def test_longitudinal_stress_hand_calc():
    # sigma_l = p*r/(2t) = 2e6*0.5/(2*0.002) = 2.5e8 Pa
    assert longitudinal_stress(2.0e6, 0.5, 0.002) == pytest.approx(2.5e8)


def test_hoop_over_longitudinal_ratio_is_two():
    p, r, t = 1.3e6, 0.83, 0.0031
    sigma_h = hoop_stress(p, r, t)
    sigma_l = longitudinal_stress(p, r, t)
    assert sigma_h / sigma_l == pytest.approx(2.0)


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_hoop_stress_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        hoop_stress(bad, 0.5, 0.002)
    with pytest.raises(ValueError):
        hoop_stress(1.0e6, bad, 0.002)
    with pytest.raises(ValueError):
        hoop_stress(1.0e6, 0.5, bad)
