import numpy as np
import pytest

from tankwall.composite.stiffness import reduced_stiffness_matrix, transformed_stiffness_matrix

E1, E2, G12, NU12 = 140e9, 10e9, 5e9, 0.30


def _Q():
    return reduced_stiffness_matrix(E1, E2, G12, NU12)


def test_Q_is_symmetric():
    Q = _Q()
    assert np.allclose(Q, Q.T)


def test_Q_off_axis_shear_terms_are_zero():
    Q = _Q()
    assert Q[0, 2] == 0.0
    assert Q[1, 2] == 0.0


def test_Q_physically_plausible_magnitudes():
    Q = _Q()
    # Q11 (fiber-dominated) should exceed Q22 (transverse-dominated)
    # for a typical carbon/epoxy UD lamina with E1 >> E2.
    assert Q[0, 0] > Q[1, 1]
    # All diagonal terms positive.
    assert Q[0, 0] > 0 and Q[1, 1] > 0 and Q[2, 2] > 0


def test_Qbar_at_zero_degrees_equals_Q():
    Q = _Q()
    Qbar0 = transformed_stiffness_matrix(Q, 0.0)
    assert np.allclose(Qbar0, Q)


def test_Qbar_at_90_degrees_swaps_11_and_22():
    Q = _Q()
    Qbar90 = transformed_stiffness_matrix(Q, 90.0)
    assert Qbar90[0, 0] == pytest.approx(Q[1, 1])
    assert Qbar90[1, 1] == pytest.approx(Q[0, 0])
    assert Qbar90[0, 1] == pytest.approx(Q[0, 1])
    assert Qbar90[2, 2] == pytest.approx(Q[2, 2])
    # No shear coupling at 0/90 (up to floating-point trig round-off,
    # which is tiny relative to the ~1e9 Pa magnitude of Q).
    assert Qbar90[0, 2] == pytest.approx(0.0, abs=1e-3)
    assert Qbar90[1, 2] == pytest.approx(0.0, abs=1e-3)


def test_Qbar_plus_and_minus_45_have_opposite_coupling_sign():
    Q = _Q()
    Qbar_p45 = transformed_stiffness_matrix(Q, 45.0)
    Qbar_m45 = transformed_stiffness_matrix(Q, -45.0)

    assert Qbar_p45[0, 2] == pytest.approx(-Qbar_m45[0, 2])
    assert Qbar_p45[1, 2] == pytest.approx(-Qbar_m45[1, 2])
    # Non-coupling terms are identical between +45 and -45.
    assert Qbar_p45[0, 0] == pytest.approx(Qbar_m45[0, 0])
    assert Qbar_p45[1, 1] == pytest.approx(Qbar_m45[1, 1])
    assert Qbar_p45[2, 2] == pytest.approx(Qbar_m45[2, 2])
    # The +45 shear-coupling term must be nonzero (a real coupling exists).
    assert abs(Qbar_p45[0, 2]) > 1e6


@pytest.mark.parametrize("bad", [0.0, -1.0])
def test_reduced_stiffness_rejects_nonpositive_moduli(bad):
    with pytest.raises(ValueError):
        reduced_stiffness_matrix(bad, E2, G12, NU12)
    with pytest.raises(ValueError):
        reduced_stiffness_matrix(E1, bad, G12, NU12)
    with pytest.raises(ValueError):
        reduced_stiffness_matrix(E1, E2, bad, NU12)


def test_reduced_stiffness_rejects_invalid_nu12():
    with pytest.raises(ValueError):
        reduced_stiffness_matrix(E1, E2, G12, 0.0)
    with pytest.raises(ValueError):
        reduced_stiffness_matrix(E1, E2, G12, 1.0)


def test_transformed_stiffness_rejects_wrong_shape():
    with pytest.raises(ValueError):
        transformed_stiffness_matrix(np.zeros((2, 2)), 0.0)
