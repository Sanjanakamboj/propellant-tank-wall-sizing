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

## Session 3 scope

This session extends the Session 2 barrel-only metallic model to a
**complete idealized axisymmetric tank**: a cylindrical barrel plus two
hemispherical end domes of the same internal radius. It adds:

- hemispherical dome geometry and volume/area (derived, no duplicated
  radius storage),
- thin-wall spherical membrane stress and its thickness inversion,
- hemispherical-dome thin-shell mass (plus an exact spherical-shell
  volume check),
- a structured complete-pressure-shell result that decomposes total
  mass into barrel and dome contributions,
- an updated Al-vs-Ti comparison on the complete pressure-shell basis.

The Session 2 barrel-only result is **preserved, not replaced** — see
`evaluate_metallic_candidate` / `examples/metallic_material_trade.py`,
still used unchanged as the `barrel` component of every Session 3
pressure-shell result.

**Still not in this session**: ellipsoidal/torispherical domes, COPV
mechanics, laminate theory, filament winding, buckling, fatigue,
cryogenic knockdowns, fittings/boss mass, final portfolio publication.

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

## Hemispherical-dome / complete pressure-shell methodology (Session 3)

### Tank geometry

`HemisphericalDomeTankGeometry` composes the existing
`CylindricalTankGeometry` (barrel radius/length as the single source of
truth) with two hemispherical end domes of the **same internal
radius**. This is an **idealized** tank shape — hemispherical ends
only, not ellipsoidal or torispherical — with derived volumes and inner
surface areas:

```
V_c    = pi * r^2 * L                    (cylindrical barrel volume)
V_d    = (4/3) * pi * r^3                (two hemispheres = one sphere)
V_tank = V_c + V_d
A_c    = 2 * pi * r * L                  (barrel inner surface area)
A_d    = 4 * pi * r^2                    (two hemispheres = one sphere)
```

### Spherical membrane stress and dome sizing

Thin-walled spherical shell membrane stress (equal biaxial, unlike the
cylinder's distinct hoop/longitudinal stresses):

```
sigma_s = p * r / (2 * t)
```

Inverted for required dome thickness:

```
t_dome = p * r / (2 * sigma_allow)
```

using **exactly the same** sizing pressure and allowable stress as the
barrel (`allowable_stress_from_material`, same basis and design
factor) — no separate dome safety factor is introduced. Because
`t_dome` has the same form as the cylinder's longitudinal-thickness
relation, and the cylinder's hoop thickness is twice its longitudinal
thickness, the model predicts (and `evaluate_dome_candidate` /
`required_spherical_thickness` verify numerically, without hard-coding
it) that:

```
t_dome = 0.5 * t_barrel,hoop
```

### Dome mass

Thin-shell mass of two hemispherical domes (= one full sphere):

```
m_dome = rho * (4 * pi * r^2) * t_dome
```

with an exact spherical-shell volume (`(4/3)*pi*[(r+t)^3 - r^3]`) used
only as a thin-vs-exact verification check, exactly parallel to the
barrel's annular-cylinder check.

### Complete pressure-shell result

`evaluate_pressure_shell_candidate` returns a `PressureShellResult`
that embeds the **unchanged Session 2 barrel result** (`.barrel`) plus
a new `DomeSizingResult` (`.dome`), and reports:

```
total_shell_mass      = barrel_mass + dome_mass
shell_mass_per_volume = total_shell_mass / internal_volume   [kg/m^3]
```

This is called an **ideal pressure-shell mass**, not a dry mass — it
still excludes bosses, openings, joints/welds, local reinforcement,
supports, plumbing, and insulation.

### Updated Al-vs-Ti comparison (representative case, same inputs as Session 2)

For r = 0.5 m, L = 1.5 m, MEOP = 2.0 MPa, burst factor = 1.5 (burst
pressure = 3.0 MPa), ultimate-at-burst, design factor = 1.0:

| Material | t_barrel (mm) | t_dome (mm) | m_barrel (kg) | m_dome (kg) | m_total (kg) | m/V (kg/m³) |
|---|---|---|---|---|---|---|
| Al 2219-T87 | 3.571 | 1.786 | 47.80 | 15.93 | 63.73 | 37.45 |
| Ti-6Al-4V | 1.579 | 0.789 | 32.96 | 10.99 | 43.95 | 25.83 |

Ti-6Al-4V remains the lighter complete pressure shell, consistent with
the Session 2 barrel-only ranking, since both the barrel and dome mass
scale with the same rho/sigma_allow index for a given material. For
this L/r = 3 geometry, the two hemispherical domes contribute exactly
25% of total shell mass for **both** materials — the dome mass fraction
here depends only on barrel geometry (r/L), not on material, because
`m_dome / m_barrel = r / L` once the common t_dome = 0.5·t_barrel,hoop
relation is substituted in.

Run `python examples/full_shell_material_trade.py` to reproduce this
table.

### Engineering interpretation

A spherical shell carries internal pressure through **equal biaxial**
membrane stress (`sigma_s` in both in-surface directions), so it needs
only half the thickness of the equivalent cylindrical hoop direction,
which alone carries the full `p*r/t` stress (the cylinder's
longitudinal direction shares the load with the hoop direction, but the
hoop direction governs). This is why, for the same pressure, radius,
and allowable stress, the domes can be thinner than the barrel wall by
exactly a factor of two.

This remains an **idealized membrane-shell comparison**: it excludes
bosses, openings, joints/welds, local reinforcement, supports,
plumbing, and insulation, and it assumes a hemispherical (not
ellipsoidal/torispherical) dome shape.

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
    geometry.py            # CylindricalTankGeometry, HemisphericalDomeTankGeometry
    materials.py            # MetallicMaterial
    material_database.py    # canonical candidate materials (Al 2219-T87, Ti-6Al-4V)
    pressures.py             # PressureRequirement (MEOP, proof/burst factors)
    membrane.py              # hoop_stress, longitudinal_stress, spherical_stress
    sizing.py                # required_thickness, required_spherical_thickness,
                              #   allowable_stress_from_material
    applicability.py         # check_thin_wall (r/t criterion)
    mass.py                  # cylindrical_shell_mass, exact_annular_cylinder_mass,
                              #   spherical_shell_mass, exact_spherical_shell_mass
    trade_study.py           # MetallicSizingResult, DomeSizingResult,
                              #   PressureShellResult, evaluate_* functions
tests/                        # analytical verification tests
examples/sanity_case.py       # Session 1 mechanics sanity case
examples/metallic_material_trade.py  # Session 2 Al-vs-Ti barrel-only trade + sensitivity
examples/full_shell_material_trade.py  # Session 3 Al-vs-Ti complete pressure-shell trade
```
