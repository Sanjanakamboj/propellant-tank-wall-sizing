import math

import pytest

from tankwall.composite.dome_resultants import (
    circumferential_membrane_resultant,
    meridional_membrane_resultant,
)
from tankwall.composite.resultants import axial_membrane_resultant, hoop_membrane_resultant


def test_dome_resultants_hand_calc():
    # p=3 MPa, r=0.5 m -> N = p*r/2 = 750,000 N/m
    assert meridional_membrane_resultant(3.0e6, 0.5) == pytest.approx(750_000.0)
    assert circumferential_membrane_resultant(3.0e6, 0.5) == pytest.approx(750_000.0)


def test_dome_resultants_are_equal():
    p, r = 1.7e6, 0.63
    Nm = meridional_membrane_resultant(p, r)
    Nc = circumferential_membrane_resultant(p, r)
    assert Nm == pytest.approx(Nc)


def test_pressure_scaling_doubles_both_dome_resultants():
    r = 0.5
    Nm1, Nc1 = meridional_membrane_resultant(1.0e6, r), circumferential_membrane_resultant(1.0e6, r)
    Nm2, Nc2 = meridional_membrane_resultant(2.0e6, r), circumferential_membrane_resultant(2.0e6, r)
    assert Nm2 == pytest.approx(2.0 * Nm1)
    assert Nc2 == pytest.approx(2.0 * Nc1)


def test_radius_scaling_doubles_both_dome_resultants():
    p = 3.0e6
    Nm1, Nc1 = meridional_membrane_resultant(p, 0.5), circumferential_membrane_resultant(p, 0.5)
    Nm2, Nc2 = meridional_membrane_resultant(p, 1.0), circumferential_membrane_resultant(p, 1.0)
    assert Nm2 == pytest.approx(2.0 * Nm1)
    assert Nc2 == pytest.approx(2.0 * Nc1)


def test_barrel_vs_dome_relationship():
    """N_dome == Nx,barrel == 0.5 * Ny,barrel for the same p, r."""
    p, r = 3.0e6, 0.5
    N_dome = meridional_membrane_resultant(p, r)
    Nx_barrel = axial_membrane_resultant(p, r)
    Ny_barrel = hoop_membrane_resultant(p, r)

    assert N_dome == pytest.approx(Nx_barrel)
    assert N_dome == pytest.approx(0.5 * Ny_barrel)


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        meridional_membrane_resultant(bad, 0.5)
    with pytest.raises(ValueError):
        meridional_membrane_resultant(1.0e6, bad)
    with pytest.raises(ValueError):
        circumferential_membrane_resultant(bad, 0.5)
    with pytest.raises(ValueError):
        circumferential_membrane_resultant(1.0e6, bad)
