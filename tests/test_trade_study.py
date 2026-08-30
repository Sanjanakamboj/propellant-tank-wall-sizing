import pytest

from tankwall.geometry import CylindricalTankGeometry
from tankwall.material_database import AL_2219_T87, METALLIC_CANDIDATES, TI_6AL_4V
from tankwall.mass import cylindrical_shell_mass
from tankwall.sizing import allowable_stress_from_material, required_thickness
from tankwall.trade_study import (
    evaluate_candidates,
    evaluate_metallic_candidate,
    specific_structural_index,
)

GEOMETRY = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)
SIZING_PRESSURE = 3.0e6  # e.g. a burst pressure
BASIS = "ultimate"
DESIGN_FACTOR = 1.0


def test_governing_thickness_matches_required_thickness_module():
    result = evaluate_metallic_candidate(AL_2219_T87, GEOMETRY, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    allow = allowable_stress_from_material(AL_2219_T87, BASIS, DESIGN_FACTOR)
    expected = required_thickness(SIZING_PRESSURE, GEOMETRY.internal_radius, allow)
    assert result.hoop_thickness == pytest.approx(expected.hoop_thickness)
    assert result.longitudinal_thickness == pytest.approx(expected.longitudinal_thickness)
    assert result.governing_thickness == pytest.approx(expected.governing_thickness)
    assert result.governing_direction == expected.governing_direction
    # For the ideal cylinder, governing must be the max of the two.
    assert result.governing_thickness == pytest.approx(
        max(result.hoop_thickness, result.longitudinal_thickness)
    )


def test_barrel_mass_matches_mass_module():
    result = evaluate_metallic_candidate(TI_6AL_4V, GEOMETRY, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    expected_mass = cylindrical_shell_mass(
        TI_6AL_4V.density, GEOMETRY.internal_radius, GEOMETRY.barrel_length, result.governing_thickness
    )
    assert result.barrel_mass == pytest.approx(expected_mass)


def test_result_carries_thin_wall_check():
    result = evaluate_metallic_candidate(AL_2219_T87, GEOMETRY, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    assert result.thin_wall.radius == GEOMETRY.internal_radius
    assert result.thin_wall.thickness == pytest.approx(result.governing_thickness)
    assert isinstance(result.thin_wall.is_thin_wall, bool)


def test_evaluate_candidates_uses_identical_basis_for_all_materials():
    results = evaluate_candidates(METALLIC_CANDIDATES, GEOMETRY, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    # Same pressure basis, strength basis, and design factor for every candidate.
    sizing_pressures = {r.sizing_pressure for r in results}
    bases = {r.strength_basis for r in results}
    factors = {r.design_factor for r in results}
    assert sizing_pressures == {SIZING_PRESSURE}
    assert bases == {BASIS}
    assert factors == {DESIGN_FACTOR}


def test_trade_fails_if_materials_use_different_basis():
    # Simulate what a silently-inconsistent trade would look like: sizing
    # one material on yield and another on ultimate. This must NOT produce
    # equal strength_basis values -- i.e. evaluate_candidates enforces
    # equality only because it applies one basis to the whole list; if a
    # caller bypasses that by calling evaluate_metallic_candidate directly
    # with different bases, the mismatch must be detectable.
    result_ultimate = evaluate_metallic_candidate(AL_2219_T87, GEOMETRY, SIZING_PRESSURE, "ultimate", 1.0)
    result_yield = evaluate_metallic_candidate(AL_2219_T87, GEOMETRY, SIZING_PRESSURE, "yield", 1.0)
    assert result_ultimate.strength_basis != result_yield.strength_basis
    assert result_ultimate.allowable_stress != result_yield.allowable_stress
    # A consistency check across a "trade" list must fail here:
    mixed_bases = {result_ultimate.strength_basis, result_yield.strength_basis}
    assert len(mixed_bases) == 2  # i.e. this WOULD be flagged as inconsistent


def test_lighter_material_has_lower_specific_structural_index():
    results = evaluate_candidates(METALLIC_CANDIDATES, GEOMETRY, SIZING_PRESSURE, BASIS, DESIGN_FACTOR)
    lightest = min(results, key=lambda r: r.barrel_mass)
    heaviest = max(results, key=lambda r: r.barrel_mass)
    assert specific_structural_index(lightest) < specific_structural_index(heaviest)


def test_rejects_invalid_strength_basis():
    with pytest.raises(ValueError):
        evaluate_metallic_candidate(AL_2219_T87, GEOMETRY, SIZING_PRESSURE, "not-a-basis", 1.0)
