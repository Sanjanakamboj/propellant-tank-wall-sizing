"""Session 5 — composite cylindrical barrel laminate sizing search.

Searches the bounded, controlled laminate design space (see
`tankwall.composite.barrel_sizing` module docstring) for the minimum-
mass laminate that satisfies the Maximum Stress first-ply failure
criterion, for the SAME tank radius and burst pressure used throughout
Sessions 1-4, and compares the result against the Session 2 metallic
barrel-only results (Al 2219-T87, Ti-6Al-4V).

This is a BARREL-ONLY comparison: composite dome mass is not modeled
yet, so no full-tank mass conclusion is drawn here.

Writes a Markdown sizing report to
`reports/composite_barrel_sizing_report_session5.md` (relative to the
repository root) — a distinct file from the Session 6 combined report
(`reports/composite_barrel_sizing_report.md`), so re-running this
script never clobbers the newer multi-criterion report. Session 6
(`examples/composite_barrel_failure_sensitivity.py`) also reproduces
this exact Session 5 result and preserves it as a reference section in
the combined report.

Run with:
    python examples/composite_barrel_sizing.py
"""

import os

from tankwall.composite import (
    CARBON_EPOXY_UD,
    evaluate_barrel_candidate,
    generate_barrel_candidates,
    select_minimum_mass_feasible,
)
from tankwall.geometry import CylindricalTankGeometry
from tankwall.material_database import AL_2219_T87, TI_6AL_4V
from tankwall.pressures import PressureRequirement
from tankwall.trade_study import evaluate_metallic_candidate

REPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")
REPORT_PATH = os.path.join(REPORT_DIR, "composite_barrel_sizing_report_session5.md")

GEOMETRY = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)
PRESSURE_REQ = PressureRequirement(meop=2.0e6, proof_factor=1.25, burst_factor=1.5)
STRENGTH_BASIS = "ultimate"
DESIGN_FACTOR = 1.0

MIN_TOTAL_PLIES = 8
MAX_TOTAL_PLIES = 40


def _format_stacking(seq) -> str:
    return "[" + "/".join(f"{int(a)}" for a in seq[: len(seq) // 2]) + "]s"


def main() -> None:
    radius = GEOMETRY.internal_radius
    length = GEOMETRY.barrel_length
    pressure = PRESSURE_REQ.burst_pressure

    print("=== Session 5: composite barrel laminate sizing search ===")
    print(f"r = {radius} m, L = {length} m, burst pressure = {pressure / 1e6:.2f} MPa")
    print(f"Material: {CARBON_EPOXY_UD.name}")
    print(f"Design space: angles {(-45, 0, 45, 90)}, symmetric, balanced +-45, "
          f"total plies in [{MIN_TOTAL_PLIES}, {MAX_TOTAL_PLIES}]")

    candidates = generate_barrel_candidates(MIN_TOTAL_PLIES, MAX_TOTAL_PLIES)
    print(f"Candidates generated: {len(candidates)}")

    results = [
        evaluate_barrel_candidate(CARBON_EPOXY_UD, c, radius, length, pressure)
        for c in candidates
    ]
    feasible = [r for r in results if r.is_feasible]
    print(f"Feasible candidates (FI < 1): {len(feasible)}")

    winner = select_minimum_mass_feasible(results)
    if winner is None:
        print("NO FEASIBLE CANDIDATE FOUND in the searched range.")
        return

    print()
    print(f"Selected stacking sequence: {_format_stacking(winner.stacking_sequence)}")
    print(f"Ply count: {winner.ply_count}")
    print(f"Laminate thickness: {winner.laminate_thickness * 1e3:.4f} mm")
    print(f"Barrel mass: {winner.barrel_mass:.4f} kg")
    print(
        f"Governing ply: index {winner.governing.ply_index} "
        f"({winner.governing.angle_deg:.0f} deg), mode: {winner.governing.governing_mode}"
    )
    print(f"Governing FI: {winner.governing.failure_index:.4f}")

    # --- Metallic barrel-only comparison (Session 2, same geometry/pressure) --
    al_result = evaluate_metallic_candidate(
        AL_2219_T87, GEOMETRY, pressure, STRENGTH_BASIS, DESIGN_FACTOR
    )
    ti_result = evaluate_metallic_candidate(
        TI_6AL_4V, GEOMETRY, pressure, STRENGTH_BASIS, DESIGN_FACTOR
    )

    print()
    print("=== Barrel-only comparison vs Session 2 metallic results ===")
    header = f"{'Candidate':<28}{'thickness (mm)':>16}{'mass (kg)':>12}{'Δ vs composite':>16}"
    print(header)
    print("-" * len(header))
    rows = [
        ("Composite (this session)", winner.laminate_thickness * 1e3, winner.barrel_mass),
        ("Al 2219-T87 (Session 2)", al_result.governing_thickness * 1e3, al_result.barrel_mass),
        ("Ti-6Al-4V (Session 2)", ti_result.governing_thickness * 1e3, ti_result.barrel_mass),
    ]
    for name, t_mm, mass in rows:
        delta = mass - winner.barrel_mass
        print(f"{name:<28}{t_mm:>16.4f}{mass:>12.4f}{delta:>+16.4f}")

    mass_diff_al = winner.barrel_mass - al_result.barrel_mass
    mass_diff_ti = winner.barrel_mass - ti_result.barrel_mass
    print()
    print(
        f"Composite barrel is {abs(mass_diff_al):.2f} kg "
        f"{'lighter' if mass_diff_al < 0 else 'heavier'} than Al 2219-T87 barrel."
    )
    print(
        f"Composite barrel is {abs(mass_diff_ti):.2f} kg "
        f"{'lighter' if mass_diff_ti < 0 else 'heavier'} than Ti-6Al-4V barrel."
    )
    print(
        "NOTE: this is a BARREL-ONLY comparison. Composite dome mass is not "
        "modeled yet, so no full-tank mass conclusion is valid from this result."
    )

    _write_markdown_report(candidates, results, winner, al_result, ti_result, radius, length, pressure)
    print(f"\nMarkdown report written to: {REPORT_PATH}")


def _write_markdown_report(candidates, results, winner, al_result, ti_result, radius, length, pressure) -> None:
    feasible = [r for r in results if r.is_feasible]
    lines = []
    lines.append("# Session 5 — Composite Barrel Sizing Report\n")
    lines.append(f"- Radius: {radius} m, barrel length: {length} m, burst pressure: {pressure / 1e6:.2f} MPa\n")
    lines.append(f"- Material: {CARBON_EPOXY_UD.name}\n")
    lines.append(
        f"- Design space: angles (0, +45, -45, 90), symmetric, balanced +-45, "
        f"total plies in [{MIN_TOTAL_PLIES}, {MAX_TOTAL_PLIES}]\n"
    )
    lines.append(f"- Candidates evaluated: {len(candidates)}\n")
    lines.append(f"- Feasible candidates (FI < 1): {len(feasible)}\n")
    lines.append("\n## Selected laminate\n")
    lines.append(f"- Stacking sequence: `{_format_stacking(winner.stacking_sequence)}`\n")
    lines.append(f"- Ply count: {winner.ply_count}\n")
    lines.append(f"- Laminate thickness: {winner.laminate_thickness * 1e3:.4f} mm\n")
    lines.append(f"- Barrel mass: {winner.barrel_mass:.4f} kg\n")
    lines.append(
        f"- Governing ply: index {winner.governing.ply_index} "
        f"({winner.governing.angle_deg:.0f} deg), mode: {winner.governing.governing_mode}\n"
    )
    lines.append(f"- Governing FI: {winner.governing.failure_index:.4f}\n")

    lines.append("\n## Barrel-only comparison vs Session 2 metallic results\n")
    lines.append("| Candidate | thickness (mm) | mass (kg) |\n")
    lines.append("|---|---|---|\n")
    lines.append(f"| Composite (this session) | {winner.laminate_thickness * 1e3:.4f} | {winner.barrel_mass:.4f} |\n")
    lines.append(f"| Al 2219-T87 (Session 2) | {al_result.governing_thickness * 1e3:.4f} | {al_result.barrel_mass:.4f} |\n")
    lines.append(f"| Ti-6Al-4V (Session 2) | {ti_result.governing_thickness * 1e3:.4f} | {ti_result.barrel_mass:.4f} |\n")

    lines.append(
        "\n**NOTE:** this is a barrel-only comparison. Composite dome mass is "
        "not modeled yet, so no full-tank mass conclusion is valid from this "
        "result.\n"
    )

    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.writelines(lines)


if __name__ == "__main__":
    main()
