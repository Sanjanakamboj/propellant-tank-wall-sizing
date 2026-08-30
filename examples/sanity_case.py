"""Representative numerical sanity case for Session 1 mechanics.

This is a mechanics sanity check only — it does NOT compare materials
or compute tank mass. It exercises the full chain: geometry -> pressure
requirement -> allowable stress -> required thickness -> thin-wall
applicability check, for one illustrative metallic tank.

Run with:
    python examples/sanity_case.py
"""

from tankwall.applicability import check_thin_wall
from tankwall.geometry import CylindricalTankGeometry
from tankwall.materials import MetallicMaterial
from tankwall.pressures import PressureRequirement
from tankwall.sizing import allowable_stress_from_material, required_thickness


def main() -> None:
    geometry = CylindricalTankGeometry(internal_radius=0.5, barrel_length=1.5)

    pressure_req = PressureRequirement(
        meop=2.0e6,        # 2 MPa MEOP (illustrative)
        proof_factor=1.25,
        burst_factor=1.5,
    )

    material = MetallicMaterial(
        name="Al-2219-T87 (illustrative, not a sourced allowable)",
        density=2840.0,
        yield_strength=350e6,
        ultimate_strength=420e6,
        youngs_modulus=73.1e9,
        poisson_ratio=0.33,
    )

    # Sizing basis: burst pressure vs. ultimate strength, design factor 1.0
    # (the burst_factor already carries the margin; this keeps the basis
    # explicit rather than double-applying margin).
    design_factor = 1.0
    allowable = allowable_stress_from_material(material, "ultimate", design_factor)

    sizing = required_thickness(
        pressure=pressure_req.burst_pressure,
        radius=geometry.internal_radius,
        allowable_stress=allowable,
    )

    thin_wall = check_thin_wall(
        radius=geometry.internal_radius,
        thickness=sizing.governing_thickness,
    )

    print("=== Session 1 mechanics sanity case ===")
    print(f"Internal radius (r):            {geometry.internal_radius:.4f} m")
    print(f"MEOP:                            {pressure_req.meop / 1e6:.3f} MPa")
    print(f"Burst factor:                    {pressure_req.burst_factor:.2f}")
    print(f"Burst pressure:                  {pressure_req.burst_pressure / 1e6:.3f} MPa")
    print(f"Material:                        {material.name}")
    print(f"Allowable stress basis:          ultimate / {design_factor:.2f}")
    print(f"Allowable stress:                {allowable / 1e6:.2f} MPa")
    print(f"Hoop required thickness:         {sizing.hoop_thickness * 1e3:.4f} mm")
    print(f"Longitudinal required thickness: {sizing.longitudinal_thickness * 1e3:.4f} mm")
    print(f"Governing thickness:             {sizing.governing_thickness * 1e3:.4f} mm "
          f"({sizing.governing_direction})")
    print(f"r/t (using governing thickness): {thin_wall.r_over_t:.2f}")
    print(f"Thin-wall applicability:         "
          f"{'OK' if thin_wall.is_thin_wall else 'VIOLATED'} "
          f"(threshold r/t >= {thin_wall.threshold:.1f})")
    if thin_wall.warning():
        print(f"WARNING: {thin_wall.warning()}")

    assert sizing.governing_direction == "hoop", "expected hoop to govern for ideal cylinder"


if __name__ == "__main__":
    main()
