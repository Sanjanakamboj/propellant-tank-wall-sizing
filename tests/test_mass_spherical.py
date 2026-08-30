import math

import pytest

from tankwall.mass import exact_spherical_shell_mass, spherical_shell_mass


def test_dome_area_is_full_sphere_area():
    r = 0.5
    area = 4.0 * math.pi * r ** 2
    # Back out the area implicitly via mass / (density * thickness).
    rho, t = 2840.0, 0.001
    mass = spherical_shell_mass(rho, r, t)
    assert mass / (rho * t) == pytest.approx(area)


def test_dome_mass_hand_calc():
    # rho=2840, r=0.5, t=0.001 -> m = rho * 4*pi*r^2 * t
    rho, r, t = 2840.0, 0.5, 0.001
    expected = rho * (4.0 * math.pi * r ** 2) * t
    assert spherical_shell_mass(rho, r, t) == pytest.approx(expected)
    assert spherical_shell_mass(rho, r, t) == pytest.approx(8.9221, rel=1e-4)


def test_thin_shell_dome_mass_agrees_closely_with_exact_shell_mass():
    rho, r, t = 2840.0, 0.5, 0.001  # r/t = 500, deep thin-wall regime
    approx_mass = spherical_shell_mass(rho, r, t)
    exact_mass = exact_spherical_shell_mass(rho, r, t)
    assert approx_mass == pytest.approx(exact_mass, rel=1e-2)


def test_thin_shell_dome_mass_diverges_more_for_thick_wall():
    rho, r = 2840.0, 0.5
    thin_t = 0.001   # r/t = 500
    thick_t = 0.1    # r/t = 5

    thin_rel_error = abs(
        spherical_shell_mass(rho, r, thin_t) - exact_spherical_shell_mass(rho, r, thin_t)
    ) / exact_spherical_shell_mass(rho, r, thin_t)
    thick_rel_error = abs(
        spherical_shell_mass(rho, r, thick_t) - exact_spherical_shell_mass(rho, r, thick_t)
    ) / exact_spherical_shell_mass(rho, r, thick_t)

    assert thick_rel_error > thin_rel_error


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_spherical_shell_mass_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        spherical_shell_mass(bad, 0.5, 0.001)
    with pytest.raises(ValueError):
        spherical_shell_mass(2840.0, bad, 0.001)
    with pytest.raises(ValueError):
        spherical_shell_mass(2840.0, 0.5, bad)
