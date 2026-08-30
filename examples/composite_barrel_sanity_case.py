"""Session 4 — representative composite cylindrical barrel sanity case.

Exercises the full CLT membrane chain:

    internal pressure -> membrane resultants (Nx, Ny)
        -> laminate mid-plane strain (eps0 = A^-1 N, via numpy.linalg.solve)
        -> ply stresses in material axes
        -> Maximum Stress first-ply failure index

Uses the SAME tank geometry and burst pressure already established in
Sessions 1-3 (r = 0.5 m, MEOP = 2.0 MPa, burst factor = 1.5 -> burst
pressure = 3.0 MPa), and one illustrative carbon/epoxy UD material in a
quasi-isotropic-type [0/45/-45/90]_s stack.

This is a MECHANICS SANITY CASE, not a sized/optimized laminate — the
ply count was chosen for a clean, recognizable stacking sequence, not
tuned to pass or fail. See README.md "Composite barrel sanity case"
for the full discussion, and the Session 4 scope note that composite
mass sizing / Al-vs-Ti-vs-composite comparison is explicitly deferred.

Run with:
    python examples/composite_barrel_sanity_case.py
"""

import numpy as np

from tankwall.composite import (
    CARBON_EPOXY_UD,
    Laminate,
    Ply,
    axial_membrane_resultant,
    extensional_matrix,
    hoop_membrane_resultant,
    max_stress_laminate_failure,
    recover_ply_stresses,
    solve_membrane_strain,
)

# --- Inputs: identical tank geometry/pressure basis as Sessions 1-3 ------

RADIUS = 0.5           # m
BURST_PRESSURE = 3.0e6  # Pa (MEOP=2.0 MPa, burst factor=1.5, per Session 1)

# Quasi-isotropic-type, symmetric, balanced stack.
STACKING_SEQUENCE_DEG = (0, 45, -45, 90, 90, -45, 45, 0)


def main() -> None:
    print("=== Session 4: composite barrel membrane sanity case ===")
    print(f"Radius: {RADIUS} m, burst pressure: {BURST_PRESSURE / 1e6:.2f} MPa")
    print(f"Material: {CARBON_EPOXY_UD.name}")
    print(f"Stacking sequence: {STACKING_SEQUENCE_DEG}")

    laminate = Laminate(tuple(Ply(CARBON_EPOXY_UD, a) for a in STACKING_SEQUENCE_DEG))
    print(f"Ply count: {laminate.ply_count}")
    print(f"Total thickness: {laminate.total_thickness * 1e3:.4f} mm")

    Nx = axial_membrane_resultant(BURST_PRESSURE, RADIUS)
    Ny = hoop_membrane_resultant(BURST_PRESSURE, RADIUS)
    Nxy = 0.0
    print(f"Nx = {Nx:,.0f} N/m, Ny = {Ny:,.0f} N/m, Nxy = {Nxy:,.0f} N/m")

    A = extensional_matrix(laminate)
    print(f"A matrix [N/m]:\n{A}")

    eps0 = solve_membrane_strain(A, [Nx, Ny, Nxy])
    print(
        f"Membrane strain: eps_x = {eps0[0]:.6e}, eps_y = {eps0[1]:.6e}, "
        f"gamma_xy = {eps0[2]:.6e}"
    )

    ply_results = recover_ply_stresses(laminate, eps0)
    governing = max_stress_laminate_failure(laminate, ply_results)

    print()
    print(f"{'Ply':>4}{'angle':>8}{'sigma1 [MPa]':>15}{'sigma2 [MPa]':>15}{'tau12 [MPa]':>14}")
    for res in ply_results:
        s1, s2, t12 = res.material_stress
        print(f"{res.ply_index:>4}{res.angle_deg:>8.0f}{s1 / 1e6:>15.2f}{s2 / 1e6:>15.2f}{t12 / 1e6:>14.2f}")

    print()
    print(
        f"Governing ply: index {governing.ply_index} "
        f"(orientation {governing.angle_deg:.0f} deg)"
    )
    print(f"Governing mode: {governing.governing_mode}")
    print(
        f"r1={governing.r1:.3f}, r2={governing.r2:.3f}, r12={governing.r12:.3f} "
        f"-> Maximum Stress FI = {governing.failure_index:.3f}"
    )
    if governing.failure_index >= 1.0:
        print(
            "Result: laminate FAILS the Maximum Stress criterion at this ply count "
            "-- expected for this illustrative, non-optimized layup; not a sized design."
        )
    else:
        print("Result: laminate PASSES the Maximum Stress criterion at this ply count.")


if __name__ == "__main__":
    main()
