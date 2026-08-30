import pytest

from tankwall.geometry import CylindricalTankGeometry, HemisphericalDomeTankGeometry
from tankwall.material_database import AL_2219_T87, METALLIC_CANDIDATES, TI_6AL_4V
from tankwall.mass import cylindrical_shell_mass, spherical_shell_mass
from tankwall.trade_study import (
    evaluate_dome_candidate,
    evaluate_metallic_candidate,
    evaluate_pressure_shell_candidate,
    evaluate_pressure_shell_candidates,
)

BARREL = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)
TANK = HemisphericalDomeTankGeometry(barrel=BARREL)
SIZING_PRESSURE = 3.0e6
BASIS = "ultimate"
DESIGN_FACTOR = 1.0


def test_dome_thickness_is_half_of_barrel_hoop_thickness():
    result = evaluate_pressure_shell_candidate(AL_2219_T87, TANK, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    assert result.dome.dome_thickness == pytest.approx(0.5 * result.barrel.hoop_thickness)


def test_total_mass_decomposes_into_barrel_plus_domes():
    result = evaluate_pressure_shell_candidate(TI_6AL_4V, TANK, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    assert result.total_shell_mass == pytest.approx(result.barrel_mass + result.dome_mass)
    assert result.barrel_mass == pytest.approx(result.barrel.barrel_mass)
    assert result.dome_mass == pytest.approx(result.dome.dome_mass)


def test_barrel_component_matches_session2_barrel_only_result():
    """The Session 2 barrel-only calculation must be reproduced exactly
    inside the Session 3 pressure-shell result -- not replaced."""
    shell_result = evaluate_pressure_shell_candidate(AL_2219_T87, TANK, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    barrel_only = evaluate_metallic_candidate(AL_2219_T87, BARREL, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    assert shell_result.barrel.governing_thickness == pytest.approx(barrel_only.governing_thickness)
    assert shell_result.barrel.barrel_mass == pytest.approx(barrel_only.barrel_mass)


def test_dome_mass_matches_mass_module():
    result = evaluate_dome_candidate(AL_2219_T87, TANK, SIZING_PRESSURE, allowable_stress=4.2e8)
    expected = spherical_shell_mass(AL_2219_T87.density, TANK.internal_radius, result.dome_thickness)
    assert result.dome_mass == pytest.approx(expected)


def test_material_basis_consistency_between_barrel_and_dome():
    result = evaluate_pressure_shell_candidate(AL_2219_T87, TANK, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    # Barrel and dome must share the exact same sizing pressure and allowable stress.
    assert result.barrel.sizing_pressure == result.dome.sizing_pressure == SIZING_PRESSURE
    assert result.barrel.allowable_stress == result.dome.allowable_stress
    assert result.barrel.strength_basis == BASIS
    assert result.barrel.design_factor == DESIGN_FACTOR


def test_evaluate_candidates_share_one_basis_across_materials():
    results = evaluate_pressure_shell_candidates(METALLIC_CANDIDATES, TANK, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    sizing_pressures = {r.sizing_pressure for r in results}
    bases = {r.strength_basis for r in results}
    factors = {r.design_factor for r in results}
    assert sizing_pressures == {SIZING_PRESSURE}
    assert bases == {BASIS}
    assert factors == {DESIGN_FACTOR}


def test_shell_mass_per_volume_uses_total_internal_volume():
    result = evaluate_pressure_shell_candidate(AL_2219_T87, TANK, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    assert result.internal_volume == pytest.approx(TANK.internal_volume)
    assert result.shell_mass_per_volume == pytest.approx(result.total_shell_mass / TANK.internal_volume)


def test_shell_mass_scales_linearly_with_sizing_pressure():
    base = evaluate_pressure_shell_candidate(AL_2219_T87, TANK, 1.0e6, BASIS, DESIGN_FACTOR)
    doubled = evaluate_pressure_shell_candidate(AL_2219_T87, TANK, 2.0e6, BASIS, DESIGN_FACTOR)
    assert doubled.total_shell_mass == pytest.approx(2.0 * base.total_shell_mass)
    assert doubled.barrel.governing_thickness == pytest.approx(2.0 * base.barrel.governing_thickness)
    assert doubled.dome.dome_thickness == pytest.approx(2.0 * base.dome.dome_thickness)


def test_thin_wall_check_carried_for_dome():
    result = evaluate_dome_candidate(AL_2219_T87, TANK, SIZING_PRESSURE, allowable_stress=4.2e8)
    assert result.thin_wall.radius == pytest.approx(TANK.internal_radius)
    assert result.thin_wall.thickness == pytest.approx(result.dome_thickness)
    assert isinstance(result.thin_wall.is_thin_wall, bool)
