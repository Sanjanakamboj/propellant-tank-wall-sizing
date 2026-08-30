"""Session 6 — composite barrel failure-criterion sensitivity.

Reruns the EXACT Session 5 design search (same candidate generation,
material, geometry, and 3.0 MPa burst-pressure resultants) but now
evaluates every candidate under THREE failure criteria — Maximum
Stress, Tsai-Hill, and Tsai-Wu — to check whether the Session 5
Maximum-Stress-only minimum-mass barrel remains feasible and optimal
once stress-interaction criteria are considered.

The Session 5 result is reproduced first, unchanged, as a historical
reference (see `examples/composite_barrel_sizing.py`, still runnable
on its own). This script does not alter the design space, pressure
case, material properties, or mass model.

Writes an updated Markdown report (superseding the Session 5 report
file, but preserving the Session 5 result inside it as a reference
section) to `reports/composite_barrel_sizing_report.md`.

Run with:
    python examples/composite_barrel_failure_sensitivity.py
"""

import os

from tankwall.composite import (
    CARBON_EPOXY_UD,
    LaminateComposition,
    evaluate_barrel_candidate,
    generate_barrel_candidates,
    select_minimum_mass_feasible,
    select_minimum_mass_multi_criterion_feasible,
)
from tankwall.geometry import CylindricalTankGeometry
from tankwall.material_database import AL_2219_T87, TI_6AL_4V
from tankwall.pressures import PressureRequirement
from tankwall.trade_study import evaluate_metallic_candidate

REPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")
REPORT_PATH = os.path.join(REPORT_DIR, "composite_barrel_sizing_report.md")

GEOMETRY = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)
PRESSURE_REQ = PressureRequirement(meop=2.0e6, proof_factor=1.25, burst_factor=1.5)
STRENGTH_BASIS = "ultimate"
DESIGN_FACTOR = 1.0

MIN_TOTAL_PLIES = 8
MAX_TOTAL_PLIES = 40

SESSION5_WINNER_COMPOSITION = LaminateComposition(half_n0=0, half_n45=6, half_n90=2)


def _format_stacking(seq) -> str:
    return "[" + "/".join(f"{int(a)}" for a in seq[: len(seq) // 2]) + "]s"


def _summarize(result) -> str:
    return (
        f"{_format_stacking(result.stacking_sequence)}, {result.ply_count} plies, "
        f"{result.laminate_thickness * 1e3:.4f} mm, {result.barrel_mass:.4f} kg -- "
        f"FI_MS={result.governing.failure_index:.4f}, "
        f"FI_TH={result.tsai_hill.failure_index:.4f}, "
        f"FI_TW={result.tsai_wu.failure_index:.4f}"
    )


def main() -> None:
    radius = GEOMETRY.internal_radius
    length = GEOMETRY.barrel_length
    pressure = PRESSURE_REQ.burst_pressure

    print("=== Session 6: composite barrel failure-criterion sensitivity ===")
    print(f"r = {radius} m, L = {length} m, burst pressure = {pressure / 1e6:.2f} MPa")
    print(f"Material: {CARBON_EPOXY_UD.name}")
    print(
        f"Design space (UNCHANGED from Session 5): angles (0, +45, -45, 90), "
        f"symmetric, balanced +-45, total plies in [{MIN_TOTAL_PLIES}, {MAX_TOTAL_PLIES}]"
    )

    # --- Step 1: reproduce Session 5 exactly ---------------------------------
    candidates = generate_barrel_candidates(MIN_TOTAL_PLIES, MAX_TOTAL_PLIES)
    results = [
        evaluate_barrel_candidate(CARBON_EPOXY_UD, c, radius, length, pressure)
        for c in candidates
    ]
    print(f"\nCandidates generated: {len(candidates)} (Session 5: 933)")

    ms_feasible = [r for r in results if r.is_feasible]
    print(f"Maximum-Stress-only feasible: {len(ms_feasible)} (Session 5: 152)")

    ms_winner = select_minimum_mass_feasible(results)
    print(f"Session 5 Maximum-Stress winner: {_summarize(ms_winner)}")
    assert ms_winner.composition == SESSION5_WINNER_COMPOSITION, "Session 5 winner must reproduce exactly"

    # --- Step 6: evaluate the Session 5 winner under all three criteria -----
    print("\n--- Session 5 winner re-evaluated under all three criteria ---")
    print(f"Maximum Stress FI: {ms_winner.governing.failure_index:.4f} -> "
          f"{'PASS' if ms_winner.is_feasible else 'FAIL'}")
    print(f"Tsai-Hill FI:      {ms_winner.tsai_hill.failure_index:.4f} -> "
          f"{'PASS' if ms_winner.tsai_hill.failure_index < 1.0 else 'FAIL'}")
    print(f"Tsai-Wu FI:        {ms_winner.tsai_wu.failure_index:.4f} -> "
          f"{'PASS' if ms_winner.tsai_wu.failure_index < 1.0 else 'FAIL'}")
    print(f"Multi-criterion feasible: {ms_winner.is_multi_criterion_feasible}")

    # --- Step 7-8: multi-criterion search and selection ----------------------
    multi_feasible = [r for r in results if r.is_multi_criterion_feasible]
    print(f"\nMulti-criterion feasible (MS AND TH AND TW): {len(multi_feasible)}")

    multi_winner = select_minimum_mass_multi_criterion_feasible(results)
    if multi_winner is None:
        print("NO MULTI-CRITERION-FEASIBLE CANDIDATE FOUND in the searched range.")
        return
    print(f"Session 6 multi-criterion winner: {_summarize(multi_winner)}")

    # --- Step 9: compare Session 5 vs Session 6 winners -----------------------
    added_plies = multi_winner.ply_count - ms_winner.ply_count
    added_thickness_mm = (multi_winner.laminate_thickness - ms_winner.laminate_thickness) * 1e3
    mass_penalty = multi_winner.barrel_mass - ms_winner.barrel_mass

    print("\n=== Session 5 vs Session 6 winner comparison ===")
    header = f"{'':<28}{'plies':>7}{'thickness (mm)':>16}{'mass (kg)':>12}{'FI_MS':>8}{'FI_TH':>8}{'FI_TW':>8}"
    print(header)
    print("-" * len(header))
    for label, r in (("Session 5 (MS-only)", ms_winner), ("Session 6 (multi-criterion)", multi_winner)):
        print(
            f"{label:<28}{r.ply_count:>7}{r.laminate_thickness * 1e3:>16.4f}{r.barrel_mass:>12.4f}"
            f"{r.governing.failure_index:>8.4f}{r.tsai_hill.failure_index:>8.4f}{r.tsai_wu.failure_index:>8.4f}"
        )
    print()
    if multi_winner.composition == ms_winner.composition:
        print("The Session 5 winner remains the winner -- interaction criteria did not change the sizing result.")
    else:
        print(f"Added plies: {added_plies}, added thickness: {added_thickness_mm:.4f} mm, "
              f"mass penalty: {mass_penalty:.4f} kg")
        print(f"Session 5 composition (half_n0, half_n45, half_n90): "
              f"{(ms_winner.composition.half_n0, ms_winner.composition.half_n45, ms_winner.composition.half_n90)}")
        print(f"Session 6 composition (half_n0, half_n45, half_n90): "
              f"{(multi_winner.composition.half_n0, multi_winner.composition.half_n45, multi_winner.composition.half_n90)}")

    # --- Step 10: metallic barrel-only comparison (updated) -------------------
    al_result = evaluate_metallic_candidate(AL_2219_T87, GEOMETRY, pressure, STRENGTH_BASIS, DESIGN_FACTOR)
    ti_result = evaluate_metallic_candidate(TI_6AL_4V, GEOMETRY, pressure, STRENGTH_BASIS, DESIGN_FACTOR)

    print("\n=== Barrel-only comparison vs Session 2 metallic results (Session 6 composite) ===")
    header2 = f"{'Candidate':<32}{'thickness (mm)':>16}{'mass (kg)':>12}"
    print(header2)
    print("-" * len(header2))
    rows = [
        ("Composite (Session 6, multi-crit.)", multi_winner.laminate_thickness * 1e3, multi_winner.barrel_mass),
        ("Al 2219-T87 (Session 2)", al_result.governing_thickness * 1e3, al_result.barrel_mass),
        ("Ti-6Al-4V (Session 2)", ti_result.governing_thickness * 1e3, ti_result.barrel_mass),
    ]
    for name, t_mm, mass in rows:
        print(f"{name:<32}{t_mm:>16.4f}{mass:>12.4f}")

    mass_diff_al = multi_winner.barrel_mass - al_result.barrel_mass
    mass_diff_ti = multi_winner.barrel_mass - ti_result.barrel_mass
    print()
    print(f"Composite barrel is {abs(mass_diff_al):.2f} kg "
          f"{'lighter' if mass_diff_al < 0 else 'heavier'} than Al 2219-T87 barrel.")
    print(f"Composite barrel is {abs(mass_diff_ti):.2f} kg "
          f"{'lighter' if mass_diff_ti < 0 else 'heavier'} than Ti-6Al-4V barrel.")
    print(
        "NOTE: this is still a BARREL-ONLY comparison. Composite dome mass is "
        "not modeled yet, so no full-tank mass conclusion is valid from this result."
    )

    _write_markdown_report(
        candidates, results, ms_winner, multi_winner, al_result, ti_result, radius, length, pressure
    )
    print(f"\nMarkdown report written to: {REPORT_PATH}")


def _write_markdown_report(candidates, results, ms_winner, multi_winner, al_result, ti_result, radius, length, pressure) -> None:
    ms_feasible = [r for r in results if r.is_feasible]
    multi_feasible = [r for r in results if r.is_multi_criterion_feasible]

    lines = []
    lines.append("# Composite Barrel Sizing Report\n\n")
    lines.append(f"- Radius: {radius} m, barrel length: {length} m, burst pressure: {pressure / 1e6:.2f} MPa\n")
    lines.append(f"- Material: {CARBON_EPOXY_UD.name}\n")
    lines.append(
        f"- Design space: angles (0, +45, -45, 90), symmetric, balanced +-45, "
        f"total plies in [{MIN_TOTAL_PLIES}, {MAX_TOTAL_PLIES}]\n"
    )
    lines.append(f"- Candidates evaluated: {len(candidates)}\n")

    lines.append("\n## Session 5 (historical reference) — Maximum Stress only\n\n")
    lines.append(f"- Maximum-Stress-feasible candidates: {len(ms_feasible)}\n")
    lines.append(f"- Selected stacking sequence: `{_format_stacking(ms_winner.stacking_sequence)}`\n")
    lines.append(f"- Ply count: {ms_winner.ply_count}, thickness: {ms_winner.laminate_thickness * 1e3:.4f} mm, "
                  f"mass: {ms_winner.barrel_mass:.4f} kg\n")
    lines.append(f"- Maximum Stress FI: {ms_winner.governing.failure_index:.4f} "
                  f"(ply {ms_winner.governing.ply_index}, {ms_winner.governing.angle_deg:.0f} deg, "
                  f"{ms_winner.governing.governing_mode})\n")
    lines.append(f"- Re-evaluated: Tsai-Hill FI = {ms_winner.tsai_hill.failure_index:.4f}, "
                  f"Tsai-Wu FI = {ms_winner.tsai_wu.failure_index:.4f}\n")
    lines.append(f"- Multi-criterion feasible: **{ms_winner.is_multi_criterion_feasible}**\n")

    lines.append("\n## Session 6 — Multi-criterion (Maximum Stress AND Tsai-Hill AND Tsai-Wu)\n\n")
    lines.append(f"- Multi-criterion-feasible candidates: {len(multi_feasible)}\n")
    lines.append(f"- Selected stacking sequence: `{_format_stacking(multi_winner.stacking_sequence)}`\n")
    lines.append(f"- Ply count: {multi_winner.ply_count}, thickness: {multi_winner.laminate_thickness * 1e3:.4f} mm, "
                  f"mass: {multi_winner.barrel_mass:.4f} kg\n")
    lines.append(f"- Maximum Stress FI: {multi_winner.governing.failure_index:.4f}\n")
    lines.append(f"- Tsai-Hill FI: {multi_winner.tsai_hill.failure_index:.4f}\n")
    lines.append(f"- Tsai-Wu FI: {multi_winner.tsai_wu.failure_index:.4f}\n")

    lines.append("\n## Session 5 vs Session 6 winner comparison\n\n")
    lines.append("| Winner | plies | thickness (mm) | mass (kg) | FI_MS | FI_TH | FI_TW |\n")
    lines.append("|---|---|---|---|---|---|---|\n")
    for label, r in (("Session 5 (MS-only)", ms_winner), ("Session 6 (multi-criterion)", multi_winner)):
        lines.append(
            f"| {label} | {r.ply_count} | {r.laminate_thickness * 1e3:.4f} | {r.barrel_mass:.4f} | "
            f"{r.governing.failure_index:.4f} | {r.tsai_hill.failure_index:.4f} | {r.tsai_wu.failure_index:.4f} |\n"
        )
    mass_penalty = multi_winner.barrel_mass - ms_winner.barrel_mass
    lines.append(f"\nMass penalty of requiring all three criteria: **{mass_penalty:.4f} kg** "
                 f"({multi_winner.ply_count - ms_winner.ply_count} added plies).\n")

    lines.append("\n## Barrel-only comparison vs Session 2 metallic results (Session 6 composite)\n\n")
    lines.append("| Candidate | thickness (mm) | mass (kg) |\n")
    lines.append("|---|---|---|\n")
    lines.append(f"| Composite (Session 6, multi-criterion) | {multi_winner.laminate_thickness * 1e3:.4f} | {multi_winner.barrel_mass:.4f} |\n")
    lines.append(f"| Al 2219-T87 (Session 2) | {al_result.governing_thickness * 1e3:.4f} | {al_result.barrel_mass:.4f} |\n")
    lines.append(f"| Ti-6Al-4V (Session 2) | {ti_result.governing_thickness * 1e3:.4f} | {ti_result.barrel_mass:.4f} |\n")

    lines.append(
        "\n**NOTE:** this remains a barrel-only comparison. Composite dome mass "
        "is not modeled yet, so no full-tank mass conclusion is valid from this "
        "result.\n"
    )

    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.writelines(lines)


if __name__ == "__main__":
    main()
