"""Session 8 — composite hemispherical dome laminate sizing search.

Searches the bounded, controlled dome laminate design space (see
`tankwall.composite.dome_sizing` module docstring) for the minimum-mass
laminate that satisfies ALL THREE failure criteria (Maximum Stress AND
Tsai-Hill AND Tsai-Wu) under the spherical (equal-biaxial) membrane
resultants, for the same tank radius and burst pressure used throughout
this project, and compares the result against the Session 3 metallic
dome-only results (Al 2219-T87, Ti-6Al-4V).

This is a DOME-ONLY comparison: barrel and dome masses are not summed
here, and no full-pressure-shell Al-vs-Ti-vs-composite conclusion is
drawn in this session.

Writes a Markdown sizing report to `reports/composite_dome_sizing_report.md`
(relative to the repository root).

Run with:
    python examples/composite_dome_sizing.py
"""

import os

from tankwall.composite import CARBON_EPOXY_UD
from tankwall.composite.dome_sizing import (
    DOME_MAX_TOTAL_PLIES,
    DOME_MIN_TOTAL_PLIES,
    evaluate_dome_candidate,
    generate_dome_candidates,
    select_minimum_mass_multi_criterion_feasible_dome,
)
from tankwall.geometry import CylindricalTankGeometry, HemisphericalDomeTankGeometry
from tankwall.material_database import AL_2219_T87, TI_6AL_4V
from tankwall.pressures import PressureRequirement
from tankwall.trade_study import evaluate_pressure_shell_candidate

REPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")
REPORT_PATH = os.path.join(REPORT_DIR, "composite_dome_sizing_report.md")

BARREL_GEOMETRY = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)
TANK_GEOMETRY = HemisphericalDomeTankGeometry(barrel=BARREL_GEOMETRY)
PRESSURE_REQ = PressureRequirement(meop=2.0e6, proof_factor=1.25, burst_factor=1.5)
STRENGTH_BASIS = "ultimate"
DESIGN_FACTOR = 1.0


def _format_stacking(seq) -> str:
    return "[" + "/".join(f"{int(a)}" for a in seq[: len(seq) // 2]) + "]s"


def main() -> None:
    radius = TANK_GEOMETRY.internal_radius
    pressure = PRESSURE_REQ.burst_pressure

    print("=== Session 8: composite dome laminate sizing search ===")
    print(f"r = {radius} m, burst pressure = {pressure / 1e6:.2f} MPa (Nm = Nc = {pressure * radius / 2:,.0f} N/m)")
    print(f"Material: {CARBON_EPOXY_UD.name}")
    print(f"Design space: angles (0, +45, -45, 90), symmetric, balanced +-45, "
          f"total plies in [{DOME_MIN_TOTAL_PLIES}, {DOME_MAX_TOTAL_PLIES}]")
    print("(An initial narrower range of [8, 20] was tried first and found "
          "ZERO feasible candidates -- see README.md for the full narrative.)")

    candidates = generate_dome_candidates(DOME_MIN_TOTAL_PLIES, DOME_MAX_TOTAL_PLIES)
    print(f"Candidates generated: {len(candidates)}")

    results = [evaluate_dome_candidate(CARBON_EPOXY_UD, c, radius, pressure) for c in candidates]
    ms_only_feasible = [r for r in results if r.analysis.max_stress.failure_index < 1.0]
    multi_feasible = [r for r in results if r.is_multi_criterion_feasible]
    print(f"Maximum-Stress-only feasible: {len(ms_only_feasible)}")
    print(f"Multi-criterion feasible (MS AND TH AND TW): {len(multi_feasible)}")

    winner = select_minimum_mass_multi_criterion_feasible_dome(results)
    if winner is None:
        print("NO MULTI-CRITERION-FEASIBLE CANDIDATE FOUND in the searched range.")
        return

    a = winner.analysis
    print()
    print(f"Selected stacking sequence: {_format_stacking(a.stacking_sequence)}")
    print(f"Ply count: {a.ply_count}")
    print(f"Laminate thickness: {a.laminate_thickness * 1e3:.4f} mm")
    print(f"Idealized composite dome mass (both domes): {winner.dome_mass:.4f} kg")
    print(f"Maximum Stress FI: {a.max_stress.failure_index:.4f} "
          f"(ply {a.max_stress.ply_index}, {a.max_stress.angle_deg:.0f} deg, {a.max_stress.governing_mode})")
    print(f"Tsai-Hill FI:      {a.tsai_hill.failure_index:.4f} (ply {a.tsai_hill.ply_index}, {a.tsai_hill.angle_deg:.0f} deg)")
    print(f"Tsai-Wu FI:        {a.tsai_wu.failure_index:.4f} (ply {a.tsai_wu.ply_index}, {a.tsai_wu.angle_deg:.0f} deg)")

    # --- Metallic dome-only comparison (Session 3, same geometry/pressure) --
    al_shell = evaluate_pressure_shell_candidate(AL_2219_T87, TANK_GEOMETRY, pressure, STRENGTH_BASIS, DESIGN_FACTOR)
    ti_shell = evaluate_pressure_shell_candidate(TI_6AL_4V, TANK_GEOMETRY, pressure, STRENGTH_BASIS, DESIGN_FACTOR)

    print()
    print("=== Dome-only comparison vs Session 3 metallic results (idealized) ===")
    header = f"{'Candidate':<32}{'dome thickness (mm)':>21}{'dome mass (kg)':>16}"
    print(header)
    print("-" * len(header))
    rows = [
        ("Composite (Session 8)", a.laminate_thickness * 1e3, winner.dome_mass),
        ("Al 2219-T87 (Session 3)", al_shell.dome.dome_thickness * 1e3, al_shell.dome.dome_mass),
        ("Ti-6Al-4V (Session 3)", ti_shell.dome.dome_thickness * 1e3, ti_shell.dome.dome_mass),
    ]
    for name, t_mm, mass in rows:
        print(f"{name:<32}{t_mm:>21.4f}{mass:>16.4f}")

    diff_al = winner.dome_mass - al_shell.dome.dome_mass
    diff_ti = winner.dome_mass - ti_shell.dome.dome_mass
    print()
    print(f"Composite dome is {abs(diff_al):.2f} kg {'lighter' if diff_al < 0 else 'heavier'} than Al 2219-T87 domes.")
    print(f"Composite dome is {abs(diff_ti):.2f} kg {'lighter' if diff_ti < 0 else 'heavier'} than Ti-6Al-4V domes.")
    print(
        "NOTE: this is a DOME-ONLY idealized comparison. Barrel and dome "
        "masses are not summed here -- no full-pressure-shell material "
        "conclusion is valid from this result."
    )

    _write_markdown_report(candidates, results, winner, al_shell, ti_shell, radius, pressure)
    print(f"\nMarkdown report written to: {REPORT_PATH}")


def _write_markdown_report(candidates, results, winner, al_shell, ti_shell, radius, pressure) -> None:
    ms_only_feasible = [r for r in results if r.analysis.max_stress.failure_index < 1.0]
    multi_feasible = [r for r in results if r.is_multi_criterion_feasible]
    a = winner.analysis

    lines = []
    lines.append("# Composite Dome Sizing Report\n\n")
    lines.append(f"- Radius: {radius} m, burst pressure: {pressure / 1e6:.2f} MPa "
                  f"(Nm = Nc = {pressure * radius / 2:,.0f} N/m)\n")
    lines.append(f"- Material: {CARBON_EPOXY_UD.name}\n")
    lines.append(
        f"- Design space: angles (0, +45, -45, 90), symmetric, balanced +-45, "
        f"total plies in [{DOME_MIN_TOTAL_PLIES}, {DOME_MAX_TOTAL_PLIES}]\n"
    )
    lines.append(
        "- An initial narrower range of [8, 20] plies was tried first and found "
        "ZERO multi-criterion-feasible candidates; the range was deliberately "
        "revised to [8, 24], confirmed to contain the same minimum-mass winner "
        "as much wider ranges (checked up to 40 plies).\n"
    )
    lines.append(f"- Candidates evaluated: {len(candidates)}\n")
    lines.append(f"- Maximum-Stress-only feasible: {len(ms_only_feasible)}\n")
    lines.append(f"- Multi-criterion feasible (MS AND TH AND TW): {len(multi_feasible)}\n")

    lines.append("\n## Selected idealized composite dome laminate\n\n")
    lines.append(f"- Stacking sequence: `{_format_stacking(a.stacking_sequence)}`\n")
    lines.append(f"- Ply count: {a.ply_count}\n")
    lines.append(f"- Laminate thickness: {a.laminate_thickness * 1e3:.4f} mm\n")
    lines.append(f"- Idealized composite dome mass (both domes): {winner.dome_mass:.4f} kg\n")
    lines.append(f"- Maximum Stress FI: {a.max_stress.failure_index:.4f} "
                  f"(ply {a.max_stress.ply_index}, {a.max_stress.angle_deg:.0f} deg, {a.max_stress.governing_mode})\n")
    lines.append(f"- Tsai-Hill FI: {a.tsai_hill.failure_index:.4f}\n")
    lines.append(f"- Tsai-Wu FI: {a.tsai_wu.failure_index:.4f}\n")

    lines.append("\n## Dome-only comparison vs Session 3 metallic results (idealized)\n\n")
    lines.append("| Candidate | dome thickness (mm) | dome mass (kg) |\n")
    lines.append("|---|---|---|\n")
    lines.append(f"| Composite (Session 8) | {a.laminate_thickness * 1e3:.4f} | {winner.dome_mass:.4f} |\n")
    lines.append(f"| Al 2219-T87 (Session 3) | {al_shell.dome.dome_thickness * 1e3:.4f} | {al_shell.dome.dome_mass:.4f} |\n")
    lines.append(f"| Ti-6Al-4V (Session 3) | {ti_shell.dome.dome_thickness * 1e3:.4f} | {ti_shell.dome.dome_mass:.4f} |\n")

    lines.append(
        "\n**NOTE:** this is a dome-only idealized comparison. Barrel and dome "
        "masses are not summed here — no full-pressure-shell material "
        "conclusion is valid from this result.\n"
    )

    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.writelines(lines)


if __name__ == "__main__":
    main()
