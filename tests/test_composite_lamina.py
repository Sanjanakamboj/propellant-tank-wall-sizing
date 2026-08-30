import math

import pytest

from tankwall.composite.lamina import CompositeLamina


def _valid_kwargs(**overrides):
    kwargs = dict(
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
    kwargs.update(overrides)
    return kwargs


def test_valid_lamina_constructs():
    lam = CompositeLamina(**_valid_kwargs())
    assert lam.name.startswith("Carbon/epoxy")


def test_nu21_derived_from_reciprocity():
    lam = CompositeLamina(**_valid_kwargs(E1=140e9, E2=10e9, nu12=0.30))
    assert lam.nu21 == pytest.approx(0.30 * 10e9 / 140e9)


@pytest.mark.parametrize(
    "field",
    ["E1", "E2", "G12", "density", "ply_thickness", "Xt", "Xc", "Yt", "Yc", "S"],
)
@pytest.mark.parametrize("bad_value", [0.0, -1.0, math.inf, math.nan])
def test_rejects_nonpositive_or_nonfinite_fields(field, bad_value):
    with pytest.raises(ValueError):
        CompositeLamina(**_valid_kwargs(**{field: bad_value}))


def test_rejects_empty_name():
    with pytest.raises(ValueError):
        CompositeLamina(**_valid_kwargs(name="  "))


def test_rejects_nu12_at_or_above_one():
    with pytest.raises(ValueError):
        CompositeLamina(**_valid_kwargs(nu12=1.0))


def test_rejects_nonpositive_nu12():
    with pytest.raises(ValueError):
        CompositeLamina(**_valid_kwargs(nu12=0.0))
