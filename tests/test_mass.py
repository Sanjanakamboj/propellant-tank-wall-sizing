import math

import pytest

from tankwall.mass import cylindrical_shell_mass, exact_annular_cylinder_mass


def test_shell_mass_hand_calc():
    # rho=2840, r=0.5, L=1.5, t=0.002
    # m = rho * 2*pi*r*L * t = 2840 * 2*pi*0.5*1.5 * 0.002
    rho, r, L, t = 2840.0, 0.5, 1.5, 0.002
    expected = rho * (2.0 * math.pi * r * L) * t
    assert cylindrical_shell_mass(rho, r, L, t) == pytest.approx(expected)
    assert cylindrical_shell_mass(rho, r, L, t) == pytest.approx(26.7664, rel=1e-4)


def test_density_scaling_doubles_mass():
    base = cylindrical_shell_mass(2000.0, 0.5, 1.5, 0.002)
    doubled = cylindrical_shell_mass(4000.0, 0.5, 1.5, 0.002)
    assert doubled == pytest.approx(2.0 * base)


def test_thickness_scaling_doubles_thin_shell_mass():
    base = cylindrical_shell_mass(2840.0, 0.5, 1.5, 0.002)
    doubled = cylindrical_shell_mass(2840.0, 0.5, 1.5, 0.004)
    assert doubled == pytest.approx(2.0 * base)


def test_thin_shell_mass_agrees_closely_with_exact_annular_mass():
    rho, r, L, t = 2840.0, 0.5, 1.5, 0.002  # r/t = 250, well within thin-wall regime
    approx_mass = cylindrical_shell_mass(rho, r, L, t)
    exact_mass = exact_annular_cylinder_mass(rho, r, L, t)
    assert approx_mass == pytest.approx(exact_mass, rel=1e-2)


def test_thin_shell_mass_diverges_more_for_thick_wall():
    rho, r, L = 2840.0, 0.5, 1.5
    thin_t = 0.002   # r/t = 250
    thick_t = 0.1    # r/t = 5, thick-wall regime

    thin_rel_error = abs(
        cylindrical_shell_mass(rho, r, L, thin_t) - exact_annular_cylinder_mass(rho, r, L, thin_t)
    ) / exact_annular_cylinder_mass(rho, r, L, thin_t)
    thick_rel_error = abs(
        cylindrical_shell_mass(rho, r, L, thick_t) - exact_annular_cylinder_mass(rho, r, L, thick_t)
    ) / exact_annular_cylinder_mass(rho, r, L, thick_t)

    assert thick_rel_error > thin_rel_error


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_shell_mass_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        cylindrical_shell_mass(bad, 0.5, 1.5, 0.002)
    with pytest.raises(ValueError):
        cylindrical_shell_mass(2840.0, bad, 1.5, 0.002)
    with pytest.raises(ValueError):
        cylindrical_shell_mass(2840.0, 0.5, bad, 0.002)
    with pytest.raises(ValueError):
        cylindrical_shell_mass(2840.0, 0.5, 1.5, bad)
