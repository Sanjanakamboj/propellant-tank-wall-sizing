import math

import pytest

from tankwall.applicability import check_thin_wall


def test_thin_wall_case_passes():
    # r/t = 0.5 / 0.002 = 250, well above the threshold of 10.
    result = check_thin_wall(radius=0.5, thickness=0.002)
    assert result.is_thin_wall
    assert result.warning() is None
    assert result.r_over_t == pytest.approx(250.0)


def test_thick_wall_case_triggers_diagnostic():
    # r/t = 0.5 / 0.1 = 5, below the threshold of 10 -> not thin-wall.
    result = check_thin_wall(radius=0.5, thickness=0.1)
    assert not result.is_thin_wall
    assert result.warning() is not None
    assert "may NOT be appropriate" in result.warning()


def test_boundary_at_threshold_is_thin_wall():
    result = check_thin_wall(radius=1.0, thickness=0.1)  # r/t == 10
    assert result.is_thin_wall


@pytest.mark.parametrize("bad", [0.0, -1.0, math.inf, math.nan])
def test_rejects_invalid_inputs(bad):
    with pytest.raises(ValueError):
        check_thin_wall(radius=bad, thickness=0.01)
    with pytest.raises(ValueError):
        check_thin_wall(radius=1.0, thickness=bad)
