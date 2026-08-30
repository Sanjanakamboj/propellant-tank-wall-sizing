"""Generate the portfolio-quality figures for the STM-03 README.

All data is pulled from the existing, verified APIs (`full_shell_comparison`,
`composite.barrel_sizing`, `composite.dome_sizing`) — no new engineering
calculations are introduced for plotting.

Writes four PNGs to `figures/` (relative to the repository root):

    figure_1_full_shell_mass.png       Al/Ti/composite stacked barrel+dome mass
    figure_2_thickness_comparison.png  barrel/dome thickness, all three concepts
    figure_3_composite_failure_margins.png  FI_MS/FI_TH/FI_TW for barrel and dome
    figure_4_dome_robustness_trade.png Selected vs. next-heavier feasible dome

Run with:
    python examples/generate_portfolio_figures.py
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from tankwall.composite import CARBON_EPOXY_UD
from tankwall.composite.dome_sizing import (
    DOME_MAX_TOTAL_PLIES,
    DOME_MIN_TOTAL_PLIES,
    evaluate_dome_candidate,
    generate_dome_candidates,
)
from tankwall.full_shell_comparison import (
    PRESSURE_REQ,
    TANK_GEOMETRY,
    build_comparison,
    check_dome_marginality,
    compute_composite_full_shell,
)

FIGURES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures")

# --- Shared visual identity --------------------------------------------------
# Palette drawn from the materials themselves: cool steel-grey for aluminum,
# darker gunmetal slate for titanium, near-black graphite for carbon/epoxy.
BG = "#F7F6F2"
INK = "#1C1B1A"
GRID = "#DBD7CE"
CRITICAL = "#B3312E"  # FI = 1 boundary, engineering "red-line" convention

COLOR_AL = "#98A2AC"
COLOR_AL_DARK = "#727C87"
COLOR_TI = "#4E5761"
COLOR_TI_DARK = "#363D45"
COLOR_COMPOSITE = "#2B2825"
COLOR_COMPOSITE_LIGHT = "#5C5650"

FONT = {"family": "DejaVu Sans"}


def _style_axes(ax):
    ax.set_facecolor(BG)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(GRID)
    ax.tick_params(colors=INK, labelsize=10)
    ax.yaxis.grid(True, color=GRID, linewidth=0.9, zorder=0)
    ax.set_axisbelow(True)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)
    ax.title.set_color(INK)


def _new_figure(figsize):
    fig, ax = plt.subplots(figsize=figsize, dpi=170)
    fig.patch.set_facecolor(BG)
    _style_axes(ax)
    return fig, ax


def figure_1_full_shell_mass(rows) -> None:
    names = [row.concept_name.replace(" (carbon/epoxy UD)", "") for row in rows]
    barrel = [row.barrel_mass for row in rows]
    dome = [row.dome_mass for row in rows]
    total = [row.total_mass for row in rows]

    barrel_colors = [COLOR_AL_DARK, COLOR_TI_DARK, COLOR_COMPOSITE]
    dome_colors = [COLOR_AL, COLOR_TI, COLOR_COMPOSITE_LIGHT]

    fig, ax = _new_figure((7.2, 5.2))
    x = range(len(names))
    ax.bar(x, barrel, width=0.55, color=barrel_colors, zorder=3, label="Barrel")
    ax.bar(x, dome, width=0.55, bottom=barrel, color=dome_colors, zorder=3, label="Domes (x2)")

    for i, (b, d, t) in enumerate(zip(barrel, dome, total)):
        ax.text(i, t + 1.3, f"{t:.2f} kg", ha="center", va="bottom", fontsize=11, color=INK, fontweight="bold")
        ax.text(i, b / 2, f"{b:.1f}", ha="center", va="center", fontsize=9, color=BG)
        ax.text(i, b + d / 2, f"{d:.1f}", ha="center", va="center", fontsize=9, color=INK)

    ax.set_xticks(list(x))
    ax.set_xticklabels(names, fontsize=11)
    ax.set_ylabel("Idealized pressure-shell mass (kg)")
    ax.set_ylim(0, max(total) * 1.18)
    ax.set_title(
        "Full idealized pressure-shell mass: barrel + domes\n"
        "r = 0.5 m, L = 1.5 m, burst pressure = 3.0 MPa",
        fontsize=13,
        pad=14,
    )
    ax.legend(loc="upper right", frameon=False, fontsize=10, labelcolor=INK)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "figure_1_full_shell_mass.png"), facecolor=BG)
    plt.close(fig)


def figure_2_thickness_comparison(rows, composite) -> None:
    names = [row.concept_name.replace(" (carbon/epoxy UD)", "") for row in rows]
    barrel_t = []
    dome_t = []
    for row in rows:
        if row.metallic_result is not None:
            barrel_t.append(row.metallic_result.barrel.governing_thickness * 1e3)
            dome_t.append(row.metallic_result.dome.dome_thickness * 1e3)
        else:
            barrel_t.append(row.composite_result.barrel.laminate_thickness * 1e3)
            dome_t.append(row.composite_result.dome.analysis.laminate_thickness * 1e3)

    fig, ax = _new_figure((7.4, 5.2))
    x = list(range(len(names)))
    width = 0.32
    bars_b = ax.bar(
        [i - width / 2 for i in x], barrel_t, width=width,
        color=[COLOR_AL_DARK, COLOR_TI_DARK, COLOR_COMPOSITE], zorder=3, label="Barrel",
    )
    bars_d = ax.bar(
        [i + width / 2 for i in x], dome_t, width=width,
        color=[COLOR_AL, COLOR_TI, COLOR_COMPOSITE_LIGHT], zorder=3, label="Domes",
    )
    for bar in list(bars_b) + list(bars_d):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.05, f"{h:.2f}", ha="center", va="bottom", fontsize=9, color=INK)

    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=11)
    ax.set_ylabel("Wall / laminate thickness (mm)")
    ax.set_title("Required thickness: metallic wall vs. composite laminate", fontsize=13, pad=14)
    ax.legend(loc="upper right", frameon=False, fontsize=10, labelcolor=INK)
    ax.set_ylim(0, max(barrel_t + dome_t) * 1.25)
    fig.text(
        0.5, -0.02,
        "Note: composite \"thickness\" is total laminate build-up (multiple plies), not a single\n"
        "isotropic wall thickness — the two are not constitutively equivalent.",
        ha="center", fontsize=9, color=INK, style="italic",
    )
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "figure_2_thickness_comparison.png"), facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def figure_3_composite_failure_margins(composite) -> None:
    criteria = ["Maximum\nStress", "Tsai-Hill", "Tsai-Wu"]
    barrel_fi = [
        composite.barrel.governing.failure_index,
        composite.barrel.tsai_hill.failure_index,
        composite.barrel.tsai_wu.failure_index,
    ]
    dome_a = composite.dome.analysis
    dome_fi = [dome_a.max_stress.failure_index, dome_a.tsai_hill.failure_index, dome_a.tsai_wu.failure_index]

    fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.2), dpi=170, sharey=True)
    fig.patch.set_facecolor(BG)
    titles = ["Composite barrel\n[45₆/-45₆/90₄]s, 32 plies", "Composite domes\n[0₅/90₆]s, 22 plies"]
    datasets = [(barrel_fi, COLOR_COMPOSITE), (dome_fi, COLOR_COMPOSITE_LIGHT)]

    for ax, title, (fi_values, color) in zip(axes, titles, datasets):
        _style_axes(ax)
        x = range(len(criteria))
        bars = ax.bar(x, fi_values, width=0.55, color=color, zorder=3)
        for bar, v in zip(bars, fi_values):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.02, f"{v:.3f}", ha="center", va="bottom", fontsize=10, color=INK)
        ax.axhline(1.0, color=CRITICAL, linestyle="--", linewidth=1.6, zorder=4)
        ax.text(len(criteria) - 0.4, 1.03, "FI = 1 (failure)", color=CRITICAL, fontsize=9, ha="right")
        ax.set_xticks(list(x))
        ax.set_xticklabels(criteria, fontsize=10)
        ax.set_title(title, fontsize=11.5)
        ax.set_ylim(0, 1.25)

    axes[0].set_ylabel("Failure index (FI)")
    fig.suptitle("Composite governing failure indices — barrel vs. domes", fontsize=13.5, y=1.02)
    fig.tight_layout()
    fig.savefig(
        os.path.join(FIGURES_DIR, "figure_3_composite_failure_margins.png"),
        facecolor=BG, bbox_inches="tight",
    )
    plt.close(fig)


def figure_4_dome_robustness_trade(composite) -> None:
    dome_candidates = generate_dome_candidates(DOME_MIN_TOTAL_PLIES, DOME_MAX_TOTAL_PLIES)
    dome_results = [
        evaluate_dome_candidate(CARBON_EPOXY_UD, c, TANK_GEOMETRY.internal_radius, PRESSURE_REQ.burst_pressure)
        for c in dome_candidates
    ]
    check = check_dome_marginality(dome_results, composite.dome)
    selected = check.selected
    heavier = check.next_heavier

    labels = [f"Selected\n{selected.analysis.ply_count} plies", f"Next-heavier feasible\n{heavier.analysis.ply_count} plies"]
    masses = [selected.dome_mass, heavier.dome_mass]
    worst_fi = [
        max(selected.analysis.max_stress.failure_index, selected.analysis.tsai_hill.failure_index, selected.analysis.tsai_wu.failure_index),
        max(heavier.analysis.max_stress.failure_index, heavier.analysis.tsai_hill.failure_index, heavier.analysis.tsai_wu.failure_index),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 5.2), dpi=170)
    fig.patch.set_facecolor(BG)

    _style_axes(ax1)
    bars = ax1.bar(labels, masses, width=0.5, color=[COLOR_COMPOSITE_LIGHT, COLOR_COMPOSITE], zorder=3)
    for bar, v in zip(bars, masses):
        ax1.text(bar.get_x() + bar.get_width() / 2, v + 0.15, f"{v:.3f} kg", ha="center", va="bottom", fontsize=10, color=INK)
    ax1.set_ylabel("Idealized dome mass (kg)")
    ax1.set_title("Dome mass", fontsize=12)
    ax1.set_ylim(0, max(masses) * 1.2)

    _style_axes(ax2)
    bars2 = ax2.bar(labels, worst_fi, width=0.5, color=[COLOR_COMPOSITE_LIGHT, COLOR_COMPOSITE], zorder=3)
    for bar, v in zip(bars2, worst_fi):
        ax2.text(bar.get_x() + bar.get_width() / 2, v + 0.02, f"{v:.3f}", ha="center", va="bottom", fontsize=10, color=INK)
    ax2.axhline(1.0, color=CRITICAL, linestyle="--", linewidth=1.6, zorder=4)
    ax2.text(0.98, 1.03, "FI = 1", color=CRITICAL, fontsize=9, ha="right", transform=ax2.get_yaxis_transform())
    ax2.set_ylabel("Worst governing FI (max of MS/TH/TW)")
    ax2.set_title("Failure margin", fontsize=12)
    ax2.set_ylim(0, 1.25)

    fig.suptitle(
        f"Composite dome robustness trade: +{masses[1] - masses[0]:.3f} kg buys "
        f"margin from {worst_fi[0]:.3f} to {worst_fi[1]:.3f}",
        fontsize=12.5, y=1.03,
    )
    fig.tight_layout()
    fig.savefig(
        os.path.join(FIGURES_DIR, "figure_4_dome_robustness_trade.png"),
        facecolor=BG, bbox_inches="tight",
    )
    plt.close(fig)


def main() -> None:
    plt.rcParams["font.family"] = FONT["family"]
    os.makedirs(FIGURES_DIR, exist_ok=True)

    rows = build_comparison()
    composite = next(r.composite_result for r in rows if r.composite_result is not None)

    figure_1_full_shell_mass(rows)
    figure_2_thickness_comparison(rows, composite)
    figure_3_composite_failure_margins(composite)
    figure_4_dome_robustness_trade(composite)

    print(f"Figures written to: {FIGURES_DIR}")
    for name in sorted(os.listdir(FIGURES_DIR)):
        print(f"  {name}")


if __name__ == "__main__":
    main()
