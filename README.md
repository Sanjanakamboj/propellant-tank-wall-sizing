# tankwall — Propellant Tank Wall Sizing (STM-03)

## Objective

A portfolio-quality aerospace structures project for preliminary
propellant-tank sizing. The project will eventually compare metallic
and composite tank concepts for a cylindrical propellant tank barrel.

## Session 1 scope

This session establishes and verifies **only** the basic pressure-vessel
mechanics used for metallic tank sizing:

- cylindrical barrel geometry,
- a metallic material representation,
- a pressure requirement representation (MEOP, proof factor, burst factor),
- thin-wall hoop and longitudinal membrane stress equations,
- inversion of those equations to required wall thickness,
- identification of the governing membrane direction,
- an explicit thin-wall applicability check,
- analytical verification tests,
- a mechanics sanity case (not a material trade study).

**Not in this session** (deferred to later sessions): tank mass
comparison, aluminum/titanium trade study, composite laminate sizing,
composite overwrapped pressure vessel (COPV) mechanics, dome
optimization, buckling, cryogenic knockdowns, weld/joint efficiency
studies, fatigue/life, final portfolio plots, GitHub publication.

## Engineering conventions

- **Units:** SI throughout — pressure in pascals (Pa), length in
  meters (m), mass in kilograms (kg), force in newtons (N), stress in
  pascals (Pa).
- **Radius/diameter:** the tank is characterized by internal radius;
  diameter is a derived quantity (`2 * radius`).
- **Wall thickness:** a single uniform thickness for the cylindrical
  barrel wall; membrane theory assumes this thickness is small
  relative to the radius (see "Thin-wall applicability" below).
- **Pressure basis:** all pressures used in the structural equations
  are **differential internal pressure relative to the external
  environment** (i.e. gauge/differential pressure, not absolute). This
  is the pressure that loads the tank wall in membrane tension.
- **Geometry scope:** the geometry model represents the **cylindrical
  barrel section only** — no dome/end-cap geometry is modeled in this
  session. "Closed ends" is an assumption used to derive the
  longitudinal stress relation (see below), not a geometric feature
  that is modeled.

## Governing equations

For a thin-walled cylindrical pressure vessel with closed ends,
internal radius `r`, wall thickness `t`, and differential internal
pressure `p`:

```
hoop stress:          sigma_h = p * r / t
longitudinal stress:  sigma_l = p * r / (2 * t)
```

For this idealized case, `sigma_h = 2 * sigma_l` always.

Inverting for a required thickness at an allowable membrane stress
`sigma_allow`:

```
t_h = p * r / sigma_allow
t_l = p * r / (2 * sigma_allow)
t_req = max(t_h, t_l)
```

Both `t_h` and `t_l` are always computed; the governing value is
determined by comparison rather than hard-coded, even though hoop
governs for this ideal case.

### Assumptions behind the membrane equations

- Thin wall (`t << r`; see applicability criterion below).
- Axisymmetric internal pressure, uniform along the barrel.
- Closed ends (pressure reacted axially by the vessel itself).
- Membrane behavior only — stress uniform through the wall thickness,
  no bending.
- Uniform wall thickness.
- No local discontinuities (nozzles, manholes, dome-to-barrel knuckles,
  support attachments).
- No weld or joint efficiency reduction.
- No external mechanical loads — internal differential pressure only.

## Allowable stress and design pressure treatment

Physical pressure, design factors, and resulting design pressures are
kept **separate and explicit** — factors are never buried inside the
stress or thickness equations:

- `PressureRequirement.meop` — Maximum Expected Operating Pressure
  (physical), Pa.
- `PressureRequirement.proof_factor`, `PressureRequirement.burst_factor`
  — explicit, named design factors (dimensionless).
- `PressureRequirement.proof_pressure`, `PressureRequirement.burst_pressure`
  — derived: `factor * meop`.

Similarly, the allowable membrane stress is never computed implicitly.
`sizing.allowable_stress_from_material(material, basis, design_factor)`
requires the caller to state explicitly:

- which strength basis is used (`"yield"` or `"ultimate"`), and
- what design factor is applied (`allowable = strength / design_factor`).

Material property values used in this session's tests and sanity case
are **illustrative round numbers for numerical-sanity purposes only**
— they are not sourced aerospace design allowables and must not be
used for real design work.

## Thin-wall applicability criterion

The thin-wall membrane equations are considered an appropriate
approximation when:

```
r / t >= 10      (equivalently t / r <= 0.1)
```

This is a widely used **engineering rule-of-thumb for preliminary
design**, not a certification or structural-code boundary (e.g. it is
not a substitute for ASME BPVC thick-wall rules). `applicability.check_thin_wall`
returns a diagnostic (`ThinWallCheck`, with `.is_thin_wall` and
`.warning()`) rather than silently accepting or raising on a violation
— callers must inspect the result and decide how to proceed. Session 1
includes a test case that deliberately violates this threshold to
confirm the diagnostic fires.

## Verification approach

All equations are verified against hand-computable analytical cases in
`tests/`, covering:

- hoop stress hand calculation,
- longitudinal stress hand calculation,
- the `sigma_h / sigma_l == 2` invariant,
- thickness inversion recovering a known thickness (hoop and
  longitudinal, independently),
- pressure-doubling doubles required thickness,
- radius-doubling doubles required thickness,
- allowable-doubling halves required thickness,
- hoop thickness exceeding longitudinal thickness by exactly 2x for
  the ideal cylinder,
- burst pressure correctly derived from MEOP and burst factor,
- rejection of invalid (nonpositive/non-finite) inputs across
  geometry, material, pressure, and sizing models,
- thin-wall applicability for both a thin-wall case and a deliberately
  thick-wall case that triggers the diagnostic.

## Installation and testing

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest
```

Run the representative mechanics sanity case:

```bash
python examples/sanity_case.py
```

## Package layout

```
src/tankwall/
    geometry.py       # CylindricalTankGeometry (barrel-only)
    materials.py       # MetallicMaterial
    pressures.py        # PressureRequirement (MEOP, proof/burst factors)
    membrane.py         # hoop_stress, longitudinal_stress
    sizing.py           # required_thickness, allowable_stress_from_material
    applicability.py    # check_thin_wall (r/t criterion)
tests/                   # analytical verification tests
examples/sanity_case.py  # representative numerical sanity case
```
