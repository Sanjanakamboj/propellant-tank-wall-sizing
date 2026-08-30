import math

import pytest

from tankwall.pressures import PressureRequirement


def test_burst_pressure_derived_from_meop_and_factor():
    req = PressureRequirement(meop=2.0e6, proof_factor=1.25, burst_factor=1.5)
    assert req.burst_pressure == pytest.approx(3.0e6)
    assert req.proof_pressure == pytest.approx(2.5e6)


def test_burst_pressure_scales_linearly_with_burst_factor():
    req_a = PressureRequirement(meop=2.0e6, proof_factor=1.0, burst_factor=1.5)
    req_b = PressureRequirement(meop=2.0e6, proof_factor=1.0, burst_factor=3.0)
    assert req_b.burst_pressure == pytest.approx(2.0 * req_a.burst_pressure)


@pytest.mark.parametrize("meop", [0.0, -1.0, math.inf, math.nan])
def test_rejects_invalid_meop(meop):
    with pytest.raises(ValueError):
        PressureRequirement(meop=meop, proof_factor=1.0, burst_factor=1.5)


@pytest.mark.parametrize("factor", [0.0, -1.0, 0.5])
def test_rejects_factors_below_one(factor):
    with pytest.raises(ValueError):
        PressureRequirement(meop=1.0e6, proof_factor=factor, burst_factor=1.5)
    with pytest.raises(ValueError):
        PressureRequirement(meop=1.0e6, proof_factor=1.0, burst_factor=factor)
