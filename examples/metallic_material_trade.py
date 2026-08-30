"""Session 2 — metallic material trade study.

Compares aluminum (Al 2219-T87) and titanium (Ti-6Al-4V) candidates for
the SAME cylindrical barrel geometry and pressure requirement, sized on
the SAME convention (ultimate-at-burst), and reports required
thickness, barrel mass, and the density/allowable "specific structural
index" that drives mass.

Also runs a single-dimension sensitivity study (burst factor variation)
to confirm t ~ p and m ~ p scaling for the thin-wall cylindrical model.

Run with:
    python examples/metallic_material_trade.py
"""

from tankwall.geometry import CylindricalTankGeometry
from tankwall.material_database import METALLIC_CANDIDATES
from tankwall.pressures import PressureRequirement
from tankwall.trade_study import (
    evaluate_candidates,
    specific_structural_index,
)

# --- Common inputs: identical for every candidate ------------------------

GEOMETRY = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)
PRESSURE_REQ = PressureRequirement(meop=2.0e6, proof_factor=1.25, burst_factor=1.5)

# Sizing convention: ultimate-at-burst (see README "Material-trade
# methodology"). Preliminary trade-study convention, not certification.
STRENGTH_BASIS = "ultimate"
DESIGN_FACTOR = 1.0


def print_table(results) -> None:
    header = (
        f"{'Material':<32}{'rho [kg/m3]':>13}{'Su [MPa]':>10}{'sigma_allow [MPa]':>19}"
        f"{'t_req [mm]':>12}{'r/t':>9}{'mass [kg]':>11}{'Δmass vs min':>14}"
    )
    print(header)
    print("-" * len(header))
    min_mass = min(r.barrel_mass for r in results)
    for r in results:
        delta = r.barrel_mass - min_mass
        delta_str = "  (lightest)" if abs(delta) < 1e-9 else f"+{delta:.3f} kg"
        print(
            f"{r.material_name:<32}{r.density:>13.1f}"
            f"{r.allowable_stress * DESIGN_FACTOR / 1e6:>10.1f}"
            f"{r.allowable_stress / 1e6:>19.1f}"
            f"{r.governing_thickness * 1e3:>12.4f}"
            f"{r.thin_wall.r_over_t:>9.2f}"
            f"{r.barrel_mass:>11.4f}"
            f"{delta_str:>14}"
        )


def main() -> None:
    print("=== Session 2: metallic material trade (ultimate-at-burst) ===")
    print(f"Geometry: r = {GEOMETRY.internal_radius} m, L = {GEOMETRY.barrel_length} m")
    print(
        f"MEOP = {PRESSURE_REQ.meop / 1e6:.2f} MPa, burst factor = "
        f"{PRESSURE_REQ.burst_factor:.2f} -> burst pressure = "
        f"{PRESSURE_REQ.burst_pressure / 1e6:.2f} MPa"
    )
    print(f"Strength basis: {STRENGTH_BASIS}, design factor = {DESIGN_FACTOR:.2f}")
    print()

    results = evaluate_candidates(
        materials=METALLIC_CANDIDATES,
        geometry=GEOMETRY,
        sizing_pressure=PRESSURE_REQ.burst_pressure,
        strength_basis=STRENGTH_BASIS,
        design_factor=DESIGN_FACTOR,
    )
    print_table(results)

    print()
    print("Specific structural index (rho / sigma_allow) — lower is better for mass:")
    for r in results:
        idx = specific_structural_index(r)
        print(f"  {r.material_name:<32} rho/sigma_allow = {idx:.6e} kg/(m^3 * Pa)")

    lightest = min(results, key=lambda r: r.barrel_mass)
    heaviest = max(results, key=lambda r: r.barrel_mass)
    print()
    print(
        f"Conclusion: {lightest.material_name} is the lighter barrel "
        f"({lightest.barrel_mass:.4f} kg vs {heaviest.barrel_mass:.4f} kg for "
        f"{heaviest.material_name}), consistent with its lower rho/sigma_allow."
    )

    # --- Sensitivity study: burst factor variation ------------------------
    print()
    print("=== Sensitivity: burst factor variation (radius, MEOP fixed) ===")
    base_factor = PRESSURE_REQ.burst_factor
    factors = [base_factor, base_factor * 2.0]
    al = METALLIC_CANDIDATES[0]
    for factor in factors:
        p_size = factor * PRESSURE_REQ.meop
        result = evaluate_candidates(
            materials=[al],
            geometry=GEOMETRY,
            sizing_pressure=p_size,
            strength_basis=STRENGTH_BASIS,
            design_factor=DESIGN_FACTOR,
        )[0]
        print(
            f"  burst_factor={factor:.2f} -> p_size={p_size / 1e6:.2f} MPa, "
            f"t_req={result.governing_thickness * 1e3:.4f} mm, "
            f"mass={result.barrel_mass:.4f} kg"
        )
    t0 = evaluate_candidates([al], GEOMETRY, factors[0] * PRESSURE_REQ.meop, STRENGTH_BASIS, DESIGN_FACTOR)[0]
    t1 = evaluate_candidates([al], GEOMETRY, factors[1] * PRESSURE_REQ.meop, STRENGTH_BASIS, DESIGN_FACTOR)[0]
    print(
        f"  Doubling burst factor doubled t_req: "
        f"{t1.governing_thickness / t0.governing_thickness:.4f}x "
        f"(expected 2.0x), and mass: {t1.barrel_mass / t0.barrel_mass:.4f}x (expected 2.0x)"
    )


if __name__ == "__main__":
    main()
