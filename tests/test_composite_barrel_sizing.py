import numpy as np
import pytest

from tankwall.composite.barrel_sizing import (
    ALLOWED_ANGLES_DEG,
    LaminateComposition,
    build_laminate,
    evaluate_barrel_candidate,
    generate_barrel_candidates,
    select_minimum_mass_feasible,
)
from tankwall.composite.lamina import CompositeLamina
from tankwall.composite.laminate import Laminate, Ply, extensional_matrix, solve_membrane_strain
from tankwall.composite.mass import composite_barrel_mass
from tankwall.composite.ply_stress import recover_ply_stresses
from tankwall.composite.failure import max_stress_laminate_failure
from tankwall.composite.resultants import axial_membrane_resultant, hoop_membrane_resultant
from tankwall.mass import cylindrical_shell_mass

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

R, L, P = 0.5, 1.5, 3.0e6


def _angle_counts(sequence):
    counts = {}
    for a in sequence:
        counts[a] = counts.get(a, 0) + 1
    return counts


# --- Candidate constraints -------------------------------------------------


def test_all_candidates_use_only_allowed_angles():
    candidates = generate_barrel_candidates(8, 24)
    for c in candidates:
        laminate = build_laminate(MATERIAL, c)
        for angle in laminate.stacking_sequence:
            assert angle in ALLOWED_ANGLES_DEG


def test_all_candidates_are_symmetric():
    candidates = generate_barrel_candidates(8, 24)
    for c in candidates:
        seq = build_laminate(MATERIAL, c).stacking_sequence
        n = len(seq)
        for i in range(n // 2):
            assert seq[i] == seq[n - 1 - i]


def test_all_candidates_are_balanced():
    candidates = generate_barrel_candidates(8, 24)
    for c in candidates:
        seq = build_laminate(MATERIAL, c).stacking_sequence
        counts = _angle_counts(seq)
        assert counts.get(45.0, 0) == counts.get(-45.0, 0)


def test_all_candidates_within_ply_count_bounds():
    candidates = generate_barrel_candidates(8, 24)
    for c in candidates:
        assert 8 <= c.total_ply_count <= 24
        assert c.total_ply_count % 2 == 0


def test_rejects_invalid_bounds():
    with pytest.raises(ValueError):
        generate_barrel_candidates(7, 24)  # odd min
    with pytest.raises(ValueError):
        generate_barrel_candidates(8, 23)  # odd max
    with pytest.raises(ValueError):
        generate_barrel_candidates(24, 8)  # max < min


# --- Determinism and duplicate elimination ---------------------------------


def test_generation_is_deterministic():
    a = generate_barrel_candidates(8, 20)
    b = generate_barrel_candidates(8, 20)
    assert a == b


def test_no_duplicate_compositions():
    candidates = generate_barrel_candidates(8, 24)
    seen = set()
    for c in candidates:
        key = (c.half_n0, c.half_n45, c.half_n90)
        assert key not in seen
        seen.add(key)


# --- Order-independence of the membrane-only A matrix ----------------------


def test_order_independence_of_A_and_response_for_same_composition():
    """Two differently-ordered, but equally symmetric and balanced,
    laminates with the SAME composition must produce the same A matrix,
    membrane strain, and governing failure index -- verified explicitly,
    not assumed."""
    # Composition: 2x 0deg, 2x +45, 2x -45, 2x 90 (8 plies), in two
    # different (still symmetric, still balanced) stacking orders.
    seq_a = (0, 45, -45, 90, 90, -45, 45, 0)
    seq_b = (45, 0, -45, 90, 90, -45, 0, 45)  # same multiset, different order

    assert sorted(seq_a) == sorted(seq_b)

    lam_a = Laminate(tuple(Ply(MATERIAL, ang) for ang in seq_a))
    lam_b = Laminate(tuple(Ply(MATERIAL, ang) for ang in seq_b))

    A_a = extensional_matrix(lam_a)
    A_b = extensional_matrix(lam_b)
    assert np.allclose(A_a, A_b)

    Nx, Ny = axial_membrane_resultant(P, R), hoop_membrane_resultant(P, R)
    eps_a = solve_membrane_strain(A_a, [Nx, Ny, 0.0])
    eps_b = solve_membrane_strain(A_b, [Nx, Ny, 0.0])
    assert np.allclose(eps_a, eps_b)

    fail_a = max_stress_laminate_failure(lam_a, recover_ply_stresses(lam_a, eps_a))
    fail_b = max_stress_laminate_failure(lam_b, recover_ply_stresses(lam_b, eps_b))
    assert fail_a.failure_index == pytest.approx(fail_b.failure_index)


# --- Failure classification -------------------------------------------------


def test_thin_composition_is_infeasible():
    composition = LaminateComposition(half_n0=0, half_n45=1, half_n90=1)  # 8 plies
    result = evaluate_barrel_candidate(MATERIAL, composition, R, L, P)
    assert not result.is_feasible
    assert result.governing.failure_index > 1.0


def test_thick_composition_of_same_family_is_feasible():
    # Same relative composition as the thin case, scaled up (5x more
    # plies of the same proportional angle mix).
    composition = LaminateComposition(half_n0=0, half_n45=5, half_n90=5)  # 40 plies
    result = evaluate_barrel_candidate(MATERIAL, composition, R, L, P)
    assert result.is_feasible
    assert result.governing.failure_index < 1.0


# --- Mass calculation --------------------------------------------------------


def test_composite_barrel_mass_hand_calc():
    composition = LaminateComposition(half_n0=2, half_n45=0, half_n90=0)  # 4 plies, all 0deg
    laminate = build_laminate(MATERIAL, composition)
    expected_thickness = 4 * MATERIAL.ply_thickness
    expected_mass = MATERIAL.density * (2.0 * np.pi * R * L) * expected_thickness
    assert composite_barrel_mass(laminate, R, L) == pytest.approx(expected_mass)


def test_composite_barrel_mass_scales_linearly_with_ply_count():
    small = build_laminate(MATERIAL, LaminateComposition(1, 0, 0))  # 2 plies
    large = build_laminate(MATERIAL, LaminateComposition(2, 0, 0))  # 4 plies
    mass_small = composite_barrel_mass(small, R, L)
    mass_large = composite_barrel_mass(large, R, L)
    assert mass_large == pytest.approx(2.0 * mass_small)


def test_composite_barrel_mass_scales_linearly_with_density():
    from dataclasses import replace

    lam_low = build_laminate(MATERIAL, LaminateComposition(1, 1, 1))
    high_density_material = replace(MATERIAL, density=2.0 * MATERIAL.density)
    lam_high = build_laminate(high_density_material, LaminateComposition(1, 1, 1))

    mass_low = composite_barrel_mass(lam_low, R, L)
    mass_high = composite_barrel_mass(lam_high, R, L)
    assert mass_high == pytest.approx(2.0 * mass_low)


def test_composite_barrel_mass_consistent_with_metallic_thin_shell_formula():
    composition = LaminateComposition(half_n0=4, half_n45=0, half_n90=0)  # 8 plies, all 0deg
    laminate = build_laminate(MATERIAL, composition)
    composite_mass = composite_barrel_mass(laminate, R, L)
    metallic_style_mass = cylindrical_shell_mass(MATERIAL.density, R, L, laminate.total_thickness)
    assert composite_mass == pytest.approx(metallic_style_mass)


def test_composite_barrel_mass_rejects_mixed_materials():
    from dataclasses import replace

    other_material = replace(MATERIAL, density=MATERIAL.density * 1.5)
    plies = (Ply(MATERIAL, 0.0), Ply(other_material, 90.0))
    laminate = Laminate(plies)
    with pytest.raises(ValueError):
        composite_barrel_mass(laminate, R, L)


# --- Selection and recomputation --------------------------------------------


def test_selected_candidate_recomputation_matches():
    candidates = generate_barrel_candidates(8, 40)
    results = [evaluate_barrel_candidate(MATERIAL, c, R, L, P) for c in candidates]
    winner = select_minimum_mass_feasible(results)
    assert winner is not None

    # Recompute the winner's laminate/thickness/strain/FI/mass completely
    # independently of the search helper.
    laminate = build_laminate(MATERIAL, winner.composition)
    assert laminate.total_thickness == pytest.approx(winner.laminate_thickness)

    Nx, Ny = axial_membrane_resultant(P, R), hoop_membrane_resultant(P, R)
    A = extensional_matrix(laminate)
    eps0 = solve_membrane_strain(A, [Nx, Ny, 0.0])
    assert np.allclose(eps0, winner.eps0)

    ply_results = recover_ply_stresses(laminate, eps0)
    governing = max_stress_laminate_failure(laminate, ply_results)
    assert governing.failure_index == pytest.approx(winner.governing.failure_index)

    mass = composite_barrel_mass(laminate, R, L)
    assert mass == pytest.approx(winner.barrel_mass)


def test_select_minimum_mass_feasible_returns_none_if_nothing_feasible():
    tiny_candidates = generate_barrel_candidates(8, 8)  # too thin to ever pass
    results = [evaluate_barrel_candidate(MATERIAL, c, R, L, P) for c in tiny_candidates]
    assert all(not r.is_feasible for r in results)
    assert select_minimum_mass_feasible(results) is None


def test_winner_is_truly_minimum_mass_among_feasible():
    candidates = generate_barrel_candidates(8, 40)
    results = [evaluate_barrel_candidate(MATERIAL, c, R, L, P) for c in candidates]
    winner = select_minimum_mass_feasible(results)
    feasible_masses = [r.barrel_mass for r in results if r.is_feasible]
    assert winner.barrel_mass == pytest.approx(min(feasible_masses))


# --- Monotonic sanity --------------------------------------------------------


def test_scaling_same_composition_reduces_strain_and_improves_FI():
    thin = LaminateComposition(half_n0=1, half_n45=2, half_n90=1)  # 8 plies
    thick = LaminateComposition(half_n0=2, half_n45=4, half_n90=2)  # 16 plies, same proportions

    result_thin = evaluate_barrel_candidate(MATERIAL, thin, R, L, P)
    result_thick = evaluate_barrel_candidate(MATERIAL, thick, R, L, P)

    assert result_thick.laminate_thickness > result_thin.laminate_thickness
    assert abs(result_thick.eps0[0]) < abs(result_thin.eps0[0])
    assert abs(result_thick.eps0[1]) < abs(result_thin.eps0[1])
    assert result_thick.governing.failure_index < result_thin.governing.failure_index
