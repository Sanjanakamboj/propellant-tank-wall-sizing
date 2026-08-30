"""Session 9 — full idealized pressure-shell material trade.

Combines the independently verified Session 2-3 metallic (Al 2219-T87,
Ti-6Al-4V) full-shell results and the independently verified Session
5-6 composite barrel + Session 8 composite dome sizing results into ONE
common, consistent comparison, using exactly the same tank geometry and
pressure requirement for every concept.

Every number below is RECOMPUTED through the existing, unchanged APIs
(no Session 3/6/8 values are hard-coded) — see
`tests/test_full_shell_comparison.py` for the regression checks.

This is an IDEALIZED PRESSURE-SHELL comparison, not a complete
propellant-tank dry-mass comparison — see the printed limitations note
and README.md "Full pressure-shell material trade" for the full list
of omitted mass/physics.

Writes a Markdown comparison report to
`reports/full_pressure_shell_comparison_report.md`.

Run with:
    python examples/full_pressure_shell_material_trade.py
"""

import os

from tankwall.composite import CARBON_EPOXY_UD
from tankwall.composite.dome_sizing import (
    DOME_MAX_TOTAL_PLIES,
    DOME_MIN_TOTAL_PLIES,
    evaluate_dome_candidate,
    generate_dome_candidates,
)
from tankwall.full_shell_comparison import (
    BARREL_GEOMETRY,
    PRESSURE_REQ,
    TANK_GEOMETRY,
    build_comparison,
    check_dome_marginality,
    compute_composite_full_shell,
)

REPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")
REPORT_PATH = os.path.join(REPORT_DIR, "full_pressure_shell_comparison_report.md")


def _format_stacking(seq) -> str:
    return "[" + "/".join(f"{int(a)}" for a in seq[: len(seq) // 2]) + "]s"


def main() -> None:
    print("=== Session 9: full idealized pressure-shell material trade ===")
    print(
        f"Geometry: r = {BARREL_GEOMETRY.internal_radius} m, "
        f"barrel L = {BARREL_GEOMETRY.barrel_length} m, hemispherical domes at same r"
    )
    print(
        f"MEOP = {PRESSURE_REQ.meop / 1e6:.2f} MPa, burst factor = {PRESSURE_REQ.burst_factor:.2f} "
        f"-> burst pressure = {PRESSURE_REQ.burst_pressure / 1e6:.2f} MPa"
    )
    print(f"Internal volume: {TANK_GEOMETRY.internal_volume:.4f} m^3 (identical for all concepts)")
    print(
        "NOTE: metallic concepts use the Session 2-3 ultimate-at-burst thin-wall "
        "sizing convention; the composite concept uses the Session 5-8 multi-criterion "
        "(Maximum Stress AND Tsai-Hill AND Tsai-Wu) first-ply CLT sizing search. "
        "Same external geometry/pressure requirement -- NOT an identical certification basis."
    )

    rows = build_comparison()

    print()
    header = (
        f"{'Concept':<28}{'barrel (kg)':>12}{'dome (kg)':>11}{'total (kg)':>12}"
        f"{'f_barrel':>10}{'f_dome':>9}{'m/V (kg/m3)':>13}{'Δ vs lightest':>15}"
    )
    print(header)
    print("-" * len(header))
    for row in rows:
        print(
            f"{row.concept_name:<28}{row.barrel_mass:>12.4f}{row.dome_mass:>11.4f}{row.total_mass:>12.4f}"
            f"{row.barrel_mass_fraction:>10.4f}{row.dome_mass_fraction:>9.4f}"
            f"{row.shell_mass_per_volume:>13.3f}{row.relative_mass_vs_lightest:>15.4f}"
        )

    lightest = min(rows, key=lambda r: r.total_mass)
    print()
    print(f"Lightest concept (actual computed ranking): {lightest.concept_name} "
          f"at {lightest.total_mass:.4f} kg")
    for row in rows:
        if row is lightest:
            continue
        pct = (row.total_mass - lightest.total_mass) / lightest.total_mass * 100.0
        print(f"  {row.concept_name} is {row.total_mass - lightest.total_mass:+.4f} kg "
              f"({pct:+.2f}%) relative to {lightest.concept_name}")

    composite_row = next(r for r in rows if r.composite_result is not None)
    composite = composite_row.composite_result
    print()
    print("=== Composite selected layups (independently sized) ===")
    print(f"Barrel: {_format_stacking(composite.barrel.stacking_sequence)}, "
          f"{composite.barrel.ply_count} plies, {composite.barrel.laminate_thickness * 1e3:.4f} mm, "
          f"{composite.barrel.barrel_mass:.4f} kg")
    print(f"  FI_MS={composite.barrel.governing.failure_index:.4f}, "
          f"FI_TH={composite.barrel.tsai_hill.failure_index:.4f}, "
          f"FI_TW={composite.barrel.tsai_wu.failure_index:.4f}")
    a = composite.dome.analysis
    print(f"Domes:  {_format_stacking(a.stacking_sequence)}, {a.ply_count} plies, "
          f"{a.laminate_thickness * 1e3:.4f} mm, {composite.dome.dome_mass:.4f} kg")
    print(f"  FI_MS={a.max_stress.failure_index:.4f}, FI_TH={a.tsai_hill.failure_index:.4f}, "
          f"FI_TW={a.tsai_wu.failure_index:.4f}")

    # --- Contribution analysis --------------------------------------------
    print()
    print("=== Barrel/dome mass-fraction comparison ===")
    for row in rows:
        print(f"  {row.concept_name}: f_barrel={row.barrel_mass_fraction:.4f}, "
              f"f_dome={row.dome_mass_fraction:.4f}")
    print(
        "Metals reproduce the fixed geometric 75/25 split (mass fraction depends only on "
        "r/L geometry once t_dome=0.5*t_barrel is substituted in, independent of material). "
        "The composite splits its total differently because barrel and dome are sized "
        "independently against different load states (Ny=2*Nx hoop-dominated barrel vs. "
        "Nm=Nc equal-biaxial dome) rather than inheriting one fixed geometric ratio."
    )

    # --- Composite dome marginality check (Step 8) --------------------------
    dome_candidates = generate_dome_candidates(DOME_MIN_TOTAL_PLIES, DOME_MAX_TOTAL_PLIES)
    dome_results = [
        evaluate_dome_candidate(CARBON_EPOXY_UD, c, TANK_GEOMETRY.internal_radius, PRESSURE_REQ.burst_pressure)
        for c in dome_candidates
    ]
    marginality = check_dome_marginality(dome_results, composite.dome)
    print()
    print("=== Composite dome marginality observation (NOT a redesign) ===")
    print(f"Selected dome: {composite.dome.dome_mass:.4f} kg, "
          f"Tsai-Hill FI = {a.tsai_hill.failure_index:.4f} (near-boundary criterion)")
    if marginality.next_heavier is not None:
        nh = marginality.next_heavier
        nh_a = nh.analysis
        delta_mass = nh.dome_mass - composite.dome.dome_mass
        worst_nh_fi = max(nh_a.max_stress.failure_index, nh_a.tsai_hill.failure_index, nh_a.tsai_wu.failure_index)
        print(f"Next heavier multi-criterion-feasible candidate: "
              f"{_format_stacking(nh_a.stacking_sequence)}, {nh.dome_mass:.4f} kg "
              f"(+{delta_mass:.4f} kg), max criterion FI = {worst_nh_fi:.4f}")
        print(
            "Moving to this next-heavier candidate would cost "
            f"{delta_mass:.4f} kg but substantially improve margin (worst FI drops from "
            f"{max(a.max_stress.failure_index, a.tsai_hill.failure_index, a.tsai_wu.failure_index):.4f} "
            f"to {worst_nh_fi:.4f}). The selected optimum is NOT replaced by this observation."
        )
    else:
        print("No next-heavier multi-criterion-feasible candidate found in the searched range.")

    print(
        "\nIMPORTANT: Tsai-Hill (0.9981) is the near-boundary criterion for the selected "
        "dome. Tsai-Hill does NOT depend on the Tsai-Wu F12 interaction-coefficient "
        "assumption -- these are separate modeling uncertainties. The selected dome should "
        "be described as marginal with respect to the assumed material/load/model inputs; "
        "changes in material strengths, pressure, or geometry could alter feasibility, but "
        "changing F12 would only affect the (currently non-critical) Tsai-Wu margin."
    )

    print(
        "\nLIMITATIONS: this is an idealized pressure-shell comparison only. It excludes "
        "metallic/composite joints, bosses/openings, plumbing interfaces, supports, a "
        "composite liner (if required), polar buildup, winding overlap, local "
        "reinforcement, dome-cylinder transition structure, buckling, fatigue, cryogenic "
        "effects, and manufacturing knockdowns -- all of which may affect the three "
        "concepts differently. This is not a complete propellant-tank dry-mass comparison."
    )

    _write_markdown_report(rows, composite, marginality)
    print(f"\nMarkdown report written to: {REPORT_PATH}")


def _write_markdown_report(rows, composite, marginality) -> None:
    lightest = min(rows, key=lambda r: r.total_mass)
    a = composite.dome.analysis

    lines = []
    lines.append("# Full Idealized Pressure-Shell Material Trade\n\n")
    lines.append(f"- Radius: {BARREL_GEOMETRY.internal_radius} m, barrel length: {BARREL_GEOMETRY.barrel_length} m\n")
    lines.append(f"- MEOP: {PRESSURE_REQ.meop / 1e6:.2f} MPa, burst factor: {PRESSURE_REQ.burst_factor:.2f}, "
                  f"burst pressure: {PRESSURE_REQ.burst_pressure / 1e6:.2f} MPa\n")
    lines.append(f"- Internal volume (identical for all concepts): {TANK_GEOMETRY.internal_volume:.4f} m^3\n")
    lines.append(
        "- Metallic concepts: Session 2-3 ultimate-at-burst thin-wall sizing. Composite "
        "concept: Session 5-8 multi-criterion (Maximum Stress AND Tsai-Hill AND Tsai-Wu) "
        "first-ply CLT sizing. Same external geometry/pressure requirement, NOT an "
        "identical certification basis.\n"
    )

    lines.append("\n## Comparison\n\n")
    lines.append("| Concept | barrel (kg) | dome (kg) | total (kg) | f_barrel | f_dome | m/V (kg/m3) | Δ vs lightest (kg) |\n")
    lines.append("|---|---|---|---|---|---|---|---|\n")
    for row in rows:
        lines.append(
            f"| {row.concept_name} | {row.barrel_mass:.4f} | {row.dome_mass:.4f} | {row.total_mass:.4f} | "
            f"{row.barrel_mass_fraction:.4f} | {row.dome_mass_fraction:.4f} | "
            f"{row.shell_mass_per_volume:.3f} | {row.relative_mass_vs_lightest:.4f} |\n"
        )
    lines.append(f"\n**Lightest concept: {lightest.concept_name}** ({lightest.total_mass:.4f} kg).\n")

    lines.append("\n## Composite selected layups\n\n")
    lines.append(f"- Barrel: `{_format_stacking(composite.barrel.stacking_sequence)}`, "
                  f"{composite.barrel.ply_count} plies, {composite.barrel.laminate_thickness * 1e3:.4f} mm, "
                  f"{composite.barrel.barrel_mass:.4f} kg -- FI_MS={composite.barrel.governing.failure_index:.4f}, "
                  f"FI_TH={composite.barrel.tsai_hill.failure_index:.4f}, FI_TW={composite.barrel.tsai_wu.failure_index:.4f}\n")
    lines.append(f"- Domes: `{_format_stacking(a.stacking_sequence)}`, {a.ply_count} plies, "
                  f"{a.laminate_thickness * 1e3:.4f} mm, {composite.dome.dome_mass:.4f} kg -- "
                  f"FI_MS={a.max_stress.failure_index:.4f}, FI_TH={a.tsai_hill.failure_index:.4f}, "
                  f"FI_TW={a.tsai_wu.failure_index:.4f}\n")

    lines.append("\n## Composite dome marginality note\n\n")
    lines.append(
        f"Selected dome Tsai-Hill FI = {a.tsai_hill.failure_index:.4f} (near-boundary). "
        "Tsai-Hill does not depend on the Tsai-Wu F12 assumption -- these are separate "
        "modeling uncertainties.\n"
    )
    if marginality.next_heavier is not None:
        nh = marginality.next_heavier
        nh_a = nh.analysis
        delta_mass = nh.dome_mass - composite.dome.dome_mass
        worst_nh_fi = max(nh_a.max_stress.failure_index, nh_a.tsai_hill.failure_index, nh_a.tsai_wu.failure_index)
        lines.append(
            f"Next-heavier multi-criterion-feasible candidate: `{_format_stacking(nh_a.stacking_sequence)}`, "
            f"{nh.dome_mass:.4f} kg (+{delta_mass:.4f} kg), worst FI = {worst_nh_fi:.4f}. "
            "This is a robustness observation only -- the selected optimum is unchanged.\n"
        )
    else:
        lines.append("No next-heavier multi-criterion-feasible candidate found in the searched range.\n")

    lines.append(
        "\n**LIMITATIONS:** idealized pressure-shell comparison only. Excludes "
        "metallic/composite joints, bosses/openings, plumbing interfaces, supports, a "
        "composite liner (if required), polar buildup, winding overlap, local "
        "reinforcement, dome-cylinder transition structure, buckling, fatigue, cryogenic "
        "effects, and manufacturing knockdowns. Not a complete propellant-tank dry-mass "
        "comparison.\n"
    )

    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.writelines(lines)


if __name__ == "__main__":
    main()
