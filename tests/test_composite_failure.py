import pytest

from tankwall.composite.lamina import CompositeLamina
from tankwall.composite.failure import max_stress_failure_index

MATERIAL = CompositeLamina(
    name="Carbon/epoxy UD (illustrative)",
    E1=140e9,
    E2=10e9,
    G12=5e9,
    nu12=0.30,
    density=1600.0,
    ply_thickness=0.000125,
    Xt=1500e6,
    Xc=1200e6,
    Yt=50e6,
    Yc=200e6,
    S=70e6,
)


def _fi(sigma1, sigma2, tau12):
    return max_stress_failure_index(0, 0.0, (sigma1, sigma2, tau12), MATERIAL)


def test_plus_Xt_boundary():
    result = _fi(MATERIAL.Xt, 0.0, 0.0)
    assert result.failure_index == pytest.approx(1.0)
    assert result.governing_mode == "fiber-tension"


def test_minus_Xc_boundary():
    result = _fi(-MATERIAL.Xc, 0.0, 0.0)
    assert result.failure_index == pytest.approx(1.0)
    assert result.governing_mode == "fiber-compression"


def test_plus_Yt_boundary():
    result = _fi(0.0, MATERIAL.Yt, 0.0)
    assert result.failure_index == pytest.approx(1.0)
    assert result.governing_mode == "transverse-tension"


def test_minus_Yc_boundary():
    result = _fi(0.0, -MATERIAL.Yc, 0.0)
    assert result.failure_index == pytest.approx(1.0)
    assert result.governing_mode == "transverse-compression"


def test_plus_S_boundary():
    result = _fi(0.0, 0.0, MATERIAL.S)
    assert result.failure_index == pytest.approx(1.0)
    assert result.governing_mode == "shear"


def test_minus_S_boundary():
    result = _fi(0.0, 0.0, -MATERIAL.S)
    assert result.failure_index == pytest.approx(1.0)
    assert result.governing_mode == "shear"


def test_below_all_allowables_is_safe():
    result = _fi(0.5 * MATERIAL.Xt, 0.5 * MATERIAL.Yt, 0.5 * MATERIAL.S)
    assert result.failure_index < 1.0


def test_above_allowable_predicts_failure():
    result = _fi(1.5 * MATERIAL.Xt, 0.0, 0.0)
    assert result.failure_index > 1.0


def test_governing_ratio_is_the_maximum():
    result = _fi(0.2 * MATERIAL.Xt, 0.9 * MATERIAL.Yt, 0.1 * MATERIAL.S)
    assert result.failure_index == pytest.approx(result.r2)
    assert result.governing_mode == "transverse-tension"
