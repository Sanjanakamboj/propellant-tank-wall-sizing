import math

import pytest

from tankwall.materials import MetallicMaterial
from tankwall.membrane import hoop_stress, longitudinal_stress
from tankwall.sizing import allowable_stress_from_material, required_thickness


def test_governing_direction_is_hoop_for_ideal_cylinder():
    result = required_thickness(pressure=2.0e6, radius=0.5, allowable_stress=3.0e8)
    assert result.governing_direction == "hoop"
    assert result.governing_thickness == pytest.approx(result.hoop_thickness)
    # Ideal closed cylinder: hoop thickness is exactly 2x longitudinal thickness.
    assert result.hoop_thickness == pytest.approx(2.0 * result.longitudinal_thickness)


def test_thickness_inversion_recovers_original_thickness_hoop():
    p, r, t_known = 2.0e6, 0.5, 0.0021
    sigma = hoop_stress(p, r, t_known)
    result = required_thickness(pressure=p, radius=r, allowable_stress=sigma)
    assert result.hoop_thickness == pytest.approx(t_known)


def test_thickness_inversion_recovers_original_thickness_longitudinal():
    p, r, t_known = 2.0e6, 0.5, 0.0011
    sigma = longitudinal_stress(p, r, t_known)
    result = required_thickness(pressure=p, radius=r, allowable_stress=sigma)
    assert result.longitudinal_thickness == pytest.approx(t_known)


def test_pressure_scaling_doubles_required_thickness():
    base = required_thickness(pressure=1.0e6, radius=0.5, allowable_stress=3.0e8)
    doubled = required_thickness(pressure=2.0e6, radius=0.5, allowable_stress=3.0e8)
    assert doubled.governing_thickness == pytest.approx(2.0 * base.governing_thickness)


def test_radius_scaling_doubles_required_thickness():
    base = required_thickness(pressure=1.0e6, radius=0.5, allowable_stress=3.0e8)
    doubled = required_thickness(pressure=1.0e6, radius=1.0, allowable_stress=3.0e8)
    assert doubled.governing_thickness == pytest.approx(2.0 * base.governing_thickness)


def test_allowable_scaling_halves_required_thickness():
    base = required_thickness(pressure=1.0e6, radius=0.5, allowable_stress=3.0e8)
    doubled_allow = required_thickness(pressure=1.0e6, radius=0.5, allowable_stress=6.0e8)
    assert doubled_allow.governing_thickness == pytest.approx(0.5 * base.governing_thickness)


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_required_thickness_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        required_thickness(pressure=bad, radius=0.5, allowable_stress=3.0e8)
    with pytest.raises(ValueError):
        required_thickness(pressure=1.0e6, radius=bad, allowable_stress=3.0e8)
    with pytest.raises(ValueError):
        required_thickness(pressure=1.0e6, radius=0.5, allowable_stress=bad)


def test_allowable_stress_from_material_yield_and_ultimate():
    mat = MetallicMaterial(
        name="Al-2219-T87 (illustrative)",
        density=2840.0,
        yield_strength=350e6,
        ultimate_strength=420e6,
        youngs_modulus=73.1e9,
        poisson_ratio=0.33,
    )
    allow_yield = allowable_stress_from_material(mat, "yield", design_factor=1.5)
    allow_ult = allowable_stress_from_material(mat, "ultimate", design_factor=2.0)
    assert allow_yield == pytest.approx(350e6 / 1.5)
    assert allow_ult == pytest.approx(420e6 / 2.0)


def test_allowable_stress_from_material_rejects_bad_basis_or_factor():
    mat = MetallicMaterial(
        name="Al-2219-T87 (illustrative)",
        density=2840.0,
        yield_strength=350e6,
        ultimate_strength=420e6,
        youngs_modulus=73.1e9,
        poisson_ratio=0.33,
    )
    with pytest.raises(ValueError):
        allowable_stress_from_material(mat, "not-a-basis", design_factor=1.5)
    with pytest.raises(ValueError):
        allowable_stress_from_material(mat, "yield", design_factor=0.5)
