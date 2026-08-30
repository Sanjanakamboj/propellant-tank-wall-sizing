import math

import pytest

from tankwall.composite.lamina import CompositeLamina
from tankwall.composite.failure import (
    tsai_hill_failure_index,
    tsai_wu_coefficients,
    tsai_wu_failure_index,
)

MATERIAL = CompositeLamina(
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


def _th(sigma1, sigma2, tau12):
    return tsai_hill_failure_index(0, 0.0, (sigma1, sigma2, tau12), MATERIAL)


def _tw(sigma1, sigma2, tau12, F12=None):
    return tsai_wu_failure_index(0, 0.0, (sigma1, sigma2, tau12), MATERIAL, F12=F12)


# --- Tsai-Hill single-axis reductions ---------------------------------------


def test_tsai_hill_pure_sigma1_reduces_to_squared_ratio():
    sigma1 = 0.6 * MATERIAL.Xt
    result = _th(sigma1, 0.0, 0.0)
    assert result.failure_index == pytest.approx((sigma1 / MATERIAL.Xt) ** 2)


def test_tsai_hill_pure_sigma1_compression_reduces_to_squared_ratio():
    sigma1 = -0.6 * MATERIAL.Xc
    result = _th(sigma1, 0.0, 0.0)
    assert result.failure_index == pytest.approx((sigma1 / MATERIAL.Xc) ** 2)


def test_tsai_hill_pure_sigma2_reduces_to_squared_ratio():
    sigma2 = 0.4 * MATERIAL.Yt
    result = _th(0.0, sigma2, 0.0)
    assert result.failure_index == pytest.approx((sigma2 / MATERIAL.Yt) ** 2)


def test_tsai_hill_pure_tau12_reduces_to_squared_ratio():
    tau12 = 0.5 * MATERIAL.S
    result = _th(0.0, 0.0, tau12)
    assert result.failure_index == pytest.approx((tau12 / MATERIAL.S) ** 2)


def test_tsai_hill_zero_stress_is_zero():
    result = _th(0.0, 0.0, 0.0)
    assert result.failure_index == pytest.approx(0.0)


# --- Tsai-Wu tensile/compressive roots --------------------------------------


def test_tsai_wu_plus_Xt_boundary():
    result = _tw(MATERIAL.Xt, 0.0, 0.0)
    assert result.failure_index == pytest.approx(1.0)


def test_tsai_wu_minus_Xc_boundary():
    result = _tw(-MATERIAL.Xc, 0.0, 0.0)
    assert result.failure_index == pytest.approx(1.0)


def test_tsai_wu_plus_Yt_boundary():
    result = _tw(0.0, MATERIAL.Yt, 0.0)
    assert result.failure_index == pytest.approx(1.0)


def test_tsai_wu_minus_Yc_boundary():
    result = _tw(0.0, -MATERIAL.Yc, 0.0)
    assert result.failure_index == pytest.approx(1.0)


def test_tsai_wu_plus_S_boundary():
    result = _tw(0.0, 0.0, MATERIAL.S)
    assert result.failure_index == pytest.approx(1.0)


def test_tsai_wu_minus_S_boundary():
    result = _tw(0.0, 0.0, -MATERIAL.S)
    assert result.failure_index == pytest.approx(1.0)


def test_tsai_wu_zero_stress_is_zero():
    result = _tw(0.0, 0.0, 0.0)
    assert result.failure_index == pytest.approx(0.0)


# --- F12 assumption ----------------------------------------------------------


def test_tsai_wu_default_F12_matches_documented_formula():
    coeffs = tsai_wu_coefficients(MATERIAL)
    expected_F12 = -0.5 * math.sqrt(coeffs.F11 * coeffs.F22)
    assert coeffs.F12 == pytest.approx(expected_F12)
    assert coeffs.F12_is_default is True


def test_tsai_wu_explicit_F12_override_is_used_verbatim():
    override = -1.0e-16
    coeffs = tsai_wu_coefficients(MATERIAL, F12=override)
    assert coeffs.F12 == pytest.approx(override)
    assert coeffs.F12_is_default is False


def test_tsai_wu_result_changes_with_F12_for_biaxial_stress():
    sigma1, sigma2 = 0.5 * MATERIAL.Xt, 0.5 * MATERIAL.Yt
    default_result = _tw(sigma1, sigma2, 0.0)
    override_result = _tw(sigma1, sigma2, 0.0, F12=0.0)
    assert default_result.failure_index != pytest.approx(override_result.failure_index)


def test_tsai_wu_rejects_nonfinite_F12_override():
    with pytest.raises(ValueError):
        tsai_wu_coefficients(MATERIAL, F12=math.nan)
    with pytest.raises(ValueError):
        tsai_wu_coefficients(MATERIAL, F12=math.inf)


# --- Mixed stress: interaction criteria differ materially from Max Stress --


def test_mixed_stress_state_where_interaction_and_max_stress_disagree():
    """Choose a biaxial (sigma1, sigma2) state where each individual
    ratio is comfortably below 1 under Maximum Stress, but the
    interaction criteria (which include cross/quadratic coupling terms)
    push the combined index meaningfully higher or lower than the
    Maximum Stress prediction -- demonstrating the criteria are NOT
    interchangeable, without asserting a specific ranking direction."""
    from tankwall.composite.failure import max_stress_failure_index

    sigma1 = 0.7 * MATERIAL.Xt
    sigma2 = 0.7 * MATERIAL.Yt
    tau12 = 0.0

    ms = max_stress_failure_index(0, 0.0, (sigma1, sigma2, tau12), MATERIAL)
    th = _th(sigma1, sigma2, tau12)
    tw = _tw(sigma1, sigma2, tau12)

    # Maximum Stress only sees the worse of the two individual ratios.
    assert ms.failure_index == pytest.approx(max(sigma1 / MATERIAL.Xt, sigma2 / MATERIAL.Yt))
    # The interaction criteria differ numerically from Maximum Stress
    # for this combined state (they include cross terms Max Stress lacks).
    assert th.failure_index != pytest.approx(ms.failure_index, rel=1e-6)
    assert tw.failure_index != pytest.approx(ms.failure_index, rel=1e-6)


# --- Maximum Stress regression (existing boundary tests, re-asserted) ------


def test_max_stress_boundaries_still_hold():
    from tankwall.composite.failure import max_stress_failure_index

    assert max_stress_failure_index(0, 0.0, (MATERIAL.Xt, 0.0, 0.0), MATERIAL).failure_index == pytest.approx(1.0)
    assert max_stress_failure_index(0, 0.0, (-MATERIAL.Xc, 0.0, 0.0), MATERIAL).failure_index == pytest.approx(1.0)
    assert max_stress_failure_index(0, 0.0, (0.0, MATERIAL.Yt, 0.0), MATERIAL).failure_index == pytest.approx(1.0)
    assert max_stress_failure_index(0, 0.0, (0.0, -MATERIAL.Yc, 0.0), MATERIAL).failure_index == pytest.approx(1.0)
    assert max_stress_failure_index(0, 0.0, (0.0, 0.0, MATERIAL.S), MATERIAL).failure_index == pytest.approx(1.0)
    assert max_stress_failure_index(0, 0.0, (0.0, 0.0, -MATERIAL.S), MATERIAL).failure_index == pytest.approx(1.0)
