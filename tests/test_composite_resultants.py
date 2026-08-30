import math

import pytest

from tankwall.composite.resultants import axial_membrane_resultant, hoop_membrane_resultant


def test_hoop_resultant_hand_calc():
    # p=3 MPa, r=0.5 m -> Ny = p*r = 1,500,000 N/m
    assert hoop_membrane_resultant(3.0e6, 0.5) == pytest.approx(1_500_000.0)


def test_axial_resultant_hand_calc():
    # Nx = p*r/2 = 750,000 N/m
    assert axial_membrane_resultant(3.0e6, 0.5) == pytest.approx(750_000.0)


def test_hoop_resultant_is_twice_axial_resultant():
    p, r = 1.7e6, 0.63
    Nx = axial_membrane_resultant(p, r)
    Ny = hoop_membrane_resultant(p, r)
    assert Ny == pytest.approx(2.0 * Nx)


def test_pressure_scaling_doubles_both_resultants():
    r = 0.5
    Nx1, Ny1 = axial_membrane_resultant(1.0e6, r), hoop_membrane_resultant(1.0e6, r)
    Nx2, Ny2 = axial_membrane_resultant(2.0e6, r), hoop_membrane_resultant(2.0e6, r)
    assert Nx2 == pytest.approx(2.0 * Nx1)
    assert Ny2 == pytest.approx(2.0 * Ny1)


def test_radius_scaling_doubles_both_resultants():
    p = 3.0e6
    Nx1, Ny1 = axial_membrane_resultant(p, 0.5), hoop_membrane_resultant(p, 0.5)
    Nx2, Ny2 = axial_membrane_resultant(p, 1.0), hoop_membrane_resultant(p, 1.0)
    assert Nx2 == pytest.approx(2.0 * Nx1)
    assert Ny2 == pytest.approx(2.0 * Ny1)


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        axial_membrane_resultant(bad, 0.5)
    with pytest.raises(ValueError):
        axial_membrane_resultant(1.0e6, bad)
    with pytest.raises(ValueError):
        hoop_membrane_resultant(bad, 0.5)
    with pytest.raises(ValueError):
        hoop_membrane_resultant(1.0e6, bad)
