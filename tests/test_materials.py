import math

import pytest

from tankwall.materials import MetallicMaterial


def _valid_kwargs(**overrides):
    kwargs = dict(
        name="Al-2219-T87 (illustrative)",
        density=2840.0,
        yield_strength=350e6,
        ultimate_strength=420e6,
        youngs_modulus=73.1e9,
        poisson_ratio=0.33,
    )
    kwargs.update(overrides)
    return kwargs


def test_valid_material_constructs():
    mat = MetallicMaterial(**_valid_kwargs())
    assert mat.name.startswith("Al-2219")


@pytest.mark.parametrize(
    "field", ["density", "yield_strength", "ultimate_strength", "youngs_modulus", "poisson_ratio"]
)
@pytest.mark.parametrize("bad_value", [0.0, -1.0, math.inf, math.nan])
def test_rejects_nonpositive_or_nonfinite_fields(field, bad_value):
    with pytest.raises(ValueError):
        MetallicMaterial(**_valid_kwargs(**{field: bad_value}))


def test_rejects_empty_name():
    with pytest.raises(ValueError):
        MetallicMaterial(**_valid_kwargs(name="   "))


def test_rejects_poisson_ratio_at_or_above_half():
    with pytest.raises(ValueError):
        MetallicMaterial(**_valid_kwargs(poisson_ratio=0.5))


def test_rejects_ultimate_below_yield():
    with pytest.raises(ValueError):
        MetallicMaterial(**_valid_kwargs(yield_strength=400e6, ultimate_strength=350e6))
