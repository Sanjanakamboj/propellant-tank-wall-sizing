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

## Session 2 scope

This session adds a **metallic material trade study** on top of the
Session 1 mechanics — comparing representative aluminum and titanium
candidates on one consistent sizing basis:

- required cylindrical wall thickness per candidate,
- cylindrical barrel shell mass per candidate,
- a normalized specific-structural-strength metric (rho / sigma_allow),
- a one-dimension sensitivity study (burst factor variation).

**Still not in this session**: composite laminate sizing, COPV
mechanics, dome sizing, buckling, fatigue/life, cryogenic knockdowns,
final portfolio publication. The geometry remains the cylindrical
barrel only — no dome mass is included anywhere in this project yet.

## Material-trade methodology (Session 2)

**Sizing convention: ultimate-at-burst.** Every candidate material in
this trade is sized against the same convention:

```
p_size      = burst_factor * MEOP     (PressureRequirement.burst_pressure)
sigma_allow = ultimate_strength / material_design_factor
```

with the same `burst_factor` and `material_design_factor` applied to
every candidate. This is the primary trade convention because Session 1
already established a burst-pressure requirement. A yield-at-operating
basis (`sigma_allow = yield_strength / design_factor`, sized against an
operating pressure) is also supported by the same
`evaluate_metallic_candidate` function for future sensitivity work, but
the two conventions are never combined into one opaque allowable, and
this session's primary results use ultimate-at-burst only.

**This is a preliminary, portfolio-level sizing convention, not a
certification rule** — it does not represent any specific program's
actual design-factor policy.

### Candidate materials

Defined once, canonically, in `src/tankwall/material_database.py` (all
scripts/tests import from there — no duplicated hard-coded values):

| Material | Density (kg/m³) | Yield (MPa) | Ultimate (MPa) | Note |
|---|---|---|---|---|
| Al 2219-T87 | 2840 | 350 | 420 | illustrative, not a sourced allowable |
| Ti-6Al-4V (annealed) | 4430 | 880 | 950 | illustrative, not a sourced allowable |

These are representative, order-of-magnitude figures for a common
cryogenic-tank aluminum and a common aerospace titanium alloy — **not**
MMPDS/AGATE-traceable design allowables. They must not be used for real
flight-hardware sizing.

### Barrel mass model

Thin-shell approximation, using the already-defined geometry and sized
governing thickness:

```
m = rho * (2 * pi * r * L) * t
```

An exact annular-cylinder volume is also implemented as a
verification/sensitivity check:

```
V_wall = pi * [(r + t)^2 - r^2] * L
```

The two masses agree closely in the thin-wall regime and diverge as
t/r grows — consistent with the thin-wall applicability limits above.

**Excluded from this mass model** (barrel-only, thin-shell scope):
domes, welds/joints, fittings/bosses, and local reinforcements. This is
a structural cylindrical-barrel shell mass only, not a total tank mass.

### Comparison result (representative case)

For r = 0.5 m, L = 1.5 m, MEOP = 2.0 MPa, burst factor = 1.5 (burst
pressure = 3.0 MPa), ultimate-at-burst, design factor = 1.0:

| Material | sigma_allow (MPa) | t_req (mm) | r/t | barrel mass (kg) |
|---|---|---|---|---|
| Al 2219-T87 | 420 | 3.571 | 140.0 | 47.80 |
| Ti-6Al-4V | 950 | 1.579 | 316.7 | 32.96 |

Run `python examples/metallic_material_trade.py` to reproduce this
table along with the specific-structural-index ranking and the
sensitivity study below.

### Engineering interpretation

A material with a higher allowable stress requires a thinner wall
(t_req = p·r/sigma_allow), but a thinner wall does not automatically
mean lower mass, because mass also scales with density:

```
m = rho * (2*pi*r*L) * t = rho * (2*pi*r*L) * (p*r/sigma_allow)
  -> for fixed p, r, L:  m ~ rho / sigma_allow
```

So the first-order mass driver is the **specific structural index**
`rho / sigma_allow` (equivalently, ranking by specific strength
`sigma_allow / rho`), not sigma_allow alone. In the representative case
above, Ti-6Al-4V has ~1.56x the density of Al 2219-T87 but ~2.26x its
ultimate strength, giving Ti-6Al-4V a lower rho/sigma_allow
(4.66e-6 vs. 6.76e-6 kg/(m³·Pa)) and consequently a **lighter** barrel
(32.96 kg vs. 47.80 kg) despite being the denser metal. The actual
computed masses — not the heuristic alone — are the basis for this
conclusion; the heuristic only explains why the computed result comes
out that way.

### Sensitivity study

One dimension varied in this session: **burst factor** (radius and
MEOP held fixed). For the thin-wall cylindrical model, both required
thickness and barrel mass scale linearly with the sizing pressure:

```
t_req ~ p_size          m ~ p_size   (for fixed r, L, sigma_allow)
```

Doubling the burst factor (1.5 -> 3.0) doubles the sizing pressure,
which doubles both t_req and barrel mass exactly (verified numerically
in `examples/metallic_material_trade.py` and analytically in
`tests/test_sizing.py` / `tests/test_mass.py`).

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
    geometry.py            # CylindricalTankGeometry (barrel-only)
    materials.py            # MetallicMaterial
    material_database.py    # canonical candidate materials (Al 2219-T87, Ti-6Al-4V)
    pressures.py             # PressureRequirement (MEOP, proof/burst factors)
    membrane.py              # hoop_stress, longitudinal_stress
    sizing.py                # required_thickness, allowable_stress_from_material
    applicability.py         # check_thin_wall (r/t criterion)
    mass.py                  # cylindrical_shell_mass, exact_annular_cylinder_mass
    trade_study.py           # MetallicSizingResult, evaluate_candidates
tests/                        # analytical verification tests
examples/sanity_case.py       # Session 1 mechanics sanity case
examples/metallic_material_trade.py  # Session 2 Al-vs-Ti trade study + sensitivity
```
