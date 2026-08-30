"""Session 3 — complete pressure-shell (barrel + hemispherical domes)
metallic material trade study.

Reuses the exact Session 2 tank inputs (geometry, pressure requirement,
sizing convention, material set) and extends the comparison from
barrel-only mass to a complete idealized pressure-shell mass: a
cylindrical barrel plus two hemispherical end domes of the same
internal radius.

The Session 2 barrel-only result is preserved and printed alongside
the new dome and total-shell results — not replaced.

Run with:
    python examples/full_shell_material_trade.py
"""

from tankwall.geometry import CylindricalTankGeometry, HemisphericalDomeTankGeometry
from tankwall.material_database import METALLIC_CANDIDATES
from tankwall.pressures import PressureRequirement
from tankwall.trade_study import evaluate_pressure_shell_candidates

# --- Common inputs: identical to Session 2 --------------------------------

BARREL_GEOMETRY = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)
TANK_GEOMETRY = HemisphericalDomeTankGeometry(barrel=BARREL_GEOMETRY)
PRESSURE_REQ = PressureRequirement(meop=2.0e6, proof_factor=1.25, burst_factor=1.5)

# Sizing convention: ultimate-at-burst, identical to Session 2, applied
# identically to the barrel and the domes (no separate dome factor).
STRENGTH_BASIS = "ultimate"
DESIGN_FACTOR = 1.0


def main() -> None:
    print("=== Session 3: complete pressure-shell metallic trade (ultimate-at-burst) ===")
    print(
        f"Geometry: barrel r = {TANK_GEOMETRY.internal_radius} m, "
        f"barrel L = {TANK_GEOMETRY.barrel_length} m, hemispherical domes at same r"
    )
    print(
        f"MEOP = {PRESSURE_REQ.meop / 1e6:.2f} MPa, burst factor = "
        f"{PRESSURE_REQ.burst_factor:.2f} -> burst pressure = "
        f"{PRESSURE_REQ.burst_pressure / 1e6:.2f} MPa"
    )
    print(f"Strength basis: {STRENGTH_BASIS}, design factor = {DESIGN_FACTOR:.2f}")
    print(f"Internal volume: {TANK_GEOMETRY.internal_volume:.4f} m^3 "
          f"(cylinder {TANK_GEOMETRY.cylindrical_volume:.4f} + "
          f"dome-equivalent sphere {TANK_GEOMETRY.dome_volume:.4f})")
    print()

    results = evaluate_pressure_shell_candidates(
        materials=METALLIC_CANDIDATES,
        geometry=TANK_GEOMETRY,
        sizing_pressure=PRESSURE_REQ.burst_pressure,
        strength_basis=STRENGTH_BASIS,
        design_factor=DESIGN_FACTOR,
    )

    header = (
        f"{'Material':<32}{'t_barrel [mm]':>14}{'t_dome [mm]':>13}"
        f"{'m_barrel [kg]':>15}{'m_dome [kg]':>13}{'m_total [kg]':>14}{'m/V [kg/m3]':>13}"
    )
    print(header)
    print("-" * len(header))
    for r in results:
        print(
            f"{r.material_name:<32}"
            f"{r.barrel.governing_thickness * 1e3:>14.4f}"
            f"{r.dome.dome_thickness * 1e3:>13.4f}"
            f"{r.barrel_mass:>15.4f}"
            f"{r.dome_mass:>13.4f}"
            f"{r.total_shell_mass:>14.4f}"
            f"{r.shell_mass_per_volume:>13.3f}"
        )

    print()
    print("Verification: t_dome == 0.5 * t_barrel,hoop for each candidate (same p, r, sigma_allow):")
    for r in results:
        ratio = r.dome.dome_thickness / r.barrel.hoop_thickness
        print(f"  {r.material_name:<32} t_dome / t_barrel,hoop = {ratio:.6f} (expected 0.5)")

    print()
    print("Dome contribution to total ideal pressure-shell mass:")
    for r in results:
        dome_fraction = r.dome_mass / r.total_shell_mass
        print(f"  {r.material_name:<32} dome mass fraction = {dome_fraction * 100:.1f}%")

    lightest = min(results, key=lambda r: r.total_shell_mass)
    heaviest = max(results, key=lambda r: r.total_shell_mass)
    print()
    print(
        f"Conclusion: {lightest.material_name} gives the lighter complete pressure "
        f"shell ({lightest.total_shell_mass:.4f} kg vs {heaviest.total_shell_mass:.4f} kg "
        f"for {heaviest.material_name}), matching the barrel-only ranking from Session 2 "
        f"since both directions scale with the same rho/sigma_allow index."
    )

    print()
    print(
        "NOTE: this is an IDEAL PRESSURE-SHELL MASS (barrel + hemispherical domes, "
        "thin-shell membrane theory only). It excludes bosses, openings, joints/welds, "
        "local reinforcement, supports, plumbing, and insulation — it is not a dry mass."
    )


if __name__ == "__main__":
    main()
