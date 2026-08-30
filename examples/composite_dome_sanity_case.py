"""Session 7 — composite hemispherical dome membrane sanity case.

Analyzes a small, FIXED set of simple symmetric/balanced laminates
under the spherical (equal-biaxial) membrane resultants, for the same
tank radius and burst pressure used throughout this project:

    r = 0.5 m, burst pressure = 3.0 MPa -> Nm = Nc = 750,000 N/m

This is a MECHANICS SANITY CASE, not a dome sizing study — the three
laminates below are simple, recognizable stacks chosen to illustrate
how equal-biaxial dome loading interacts with laminate orientation,
not tuned to pass or fail. See README.md "Composite dome membrane
mechanics" for the coordinate convention and modeling limitations
(this is a LOCAL, single-patch membrane model — no geodesic filament
paths, no bending, no bosses; see the full limitations list there).

Run with:
    python examples/composite_dome_sanity_case.py
"""

from tankwall.composite import (
    CARBON_EPOXY_UD,
    Laminate,
    Ply,
    analyze_dome_laminate,
    axial_membrane_resultant,
    hoop_membrane_resultant,
)
from tankwall.composite.dome_resultants import (
    circumferential_membrane_resultant,
    meridional_membrane_resultant,
)

RADIUS = 0.5           # m
BURST_PRESSURE = 3.0e6  # Pa

LAMINATES = {
    "[0/90]s": (0, 90, 90, 0),
    "[45/-45]s": (45, -45, -45, 45),
    "[0/45/-45/90]s": (0, 45, -45, 90, 90, -45, 45, 0),
}


def main() -> None:
    print("=== Session 7: composite dome membrane sanity case ===")
    print(f"Radius: {RADIUS} m, burst pressure: {BURST_PRESSURE / 1e6:.2f} MPa")
    print(f"Material: {CARBON_EPOXY_UD.name}")

    Nm = meridional_membrane_resultant(BURST_PRESSURE, RADIUS)
    Nc = circumferential_membrane_resultant(BURST_PRESSURE, RADIUS)
    Nx_barrel = axial_membrane_resultant(BURST_PRESSURE, RADIUS)
    Ny_barrel = hoop_membrane_resultant(BURST_PRESSURE, RADIUS)
    print(f"Dome resultants:   Nm = Nc = {Nm:,.0f} N/m")
    print(f"Barrel resultants: Nx = {Nx_barrel:,.0f} N/m, Ny = {Ny_barrel:,.0f} N/m")
    print(f"Check: N_dome == Nx_barrel: {Nm == Nx_barrel}; "
          f"N_dome == 0.5*Ny_barrel: {Nm == Ny_barrel / 2.0}")

    print()
    header = (
        f"{'Layup':<18}{'plies':>7}{'t (mm)':>9}{'eps_m':>12}{'eps_c':>12}"
        f"{'FI_MS':>8}{'FI_TH':>8}{'FI_TW':>8}{'gov ply (angle, mode)':>28}"
    )
    print(header)
    print("-" * len(header))

    for name, angles in LAMINATES.items():
        laminate = Laminate(tuple(Ply(CARBON_EPOXY_UD, a) for a in angles))
        result = analyze_dome_laminate(laminate, BURST_PRESSURE, RADIUS)
        eps_m, eps_c, _ = result.eps0
        gov = f"{result.max_stress.ply_index} ({result.max_stress.angle_deg:.0f} deg, {result.max_stress.governing_mode})"
        print(
            f"{name:<18}{result.ply_count:>7}{result.laminate_thickness * 1e3:>9.3f}"
            f"{eps_m:>12.4e}{eps_c:>12.4e}"
            f"{result.max_stress.failure_index:>8.3f}{result.tsai_hill.failure_index:>8.3f}"
            f"{result.tsai_wu.failure_index:>8.3f}{gov:>28}"
        )

    print()
    print(
        "All three layups are thin, FIXED sanity stacks (0.5-1.0 mm) -- none are\n"
        "sized to pass. Equal biaxial loading (Nm == Nc) makes [0/90]s and\n"
        "[45/-45]s behave with equal normal strains (eps_m == eps_c) by symmetry\n"
        "of their composition; this does not hold for an arbitrary asymmetric\n"
        "0/90 mix (see tests/test_composite_dome_analysis.py)."
    )
    print(
        "\nNOTE: this is a LOCAL, single-patch CLT membrane model of the dome.\n"
        "It does NOT model geodesic filament paths, changing fiber angle over\n"
        "the dome surface, polar thickness build-up, bosses, winding-process\n"
        "constraints, liner/load-sharing, local bending, or dome-cylinder\n"
        "junction effects. It is a preliminary structural comparison layer only."
    )


if __name__ == "__main__":
    main()
