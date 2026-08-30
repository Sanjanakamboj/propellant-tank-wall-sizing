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

## Session 4 scope

This session introduces the **composite cylindrical barrel membrane
mechanics foundation**, in a new `tankwall.composite` subpackage kept
structurally separate from the metallic model (Sessions 1-3). It
implements Classical Lamination Theory (CLT), membrane-only:

- pressure-induced cylindrical membrane resultants (Nx, Ny) — a
  thickness-independent quantity distinct from metallic membrane
  stress,
- an orthotropic composite lamina representation,
- the reduced stiffness matrix Q and its transformation Qbar,
- a laminate stacking sequence and its extensional matrix A,
- the membrane strain solution `N = A @ eps0` (via `numpy.linalg.solve`),
- ply stress recovery in material axes,
- a Maximum Stress first-ply failure criterion,
- a representative composite barrel sanity case (reusing the Session
  1-3 tank geometry and burst pressure).

**Still not in this session**: composite dome/COPV mechanics, laminate
optimization or minimum-mass search, buckling, damage tolerance,
fatigue, cryogenic knockdowns, and — critically — **no Al-vs-Ti-vs-
composite mass comparison is made yet**. This session only verifies the
composite pressure mechanics in isolation.

All 121 metallic tests from Sessions 1-3 remain unchanged and passing.

## Session 5 scope

This session uses the verified Session 4 CLT mechanics (unchanged) to
**size** the composite cylindrical barrel: a bounded, controlled
laminate search over ply composition, evaluated against the same
burst-pressure resultants, selecting the minimum-mass laminate that
satisfies Maximum Stress (FI < 1). It adds:

- a bounded, documented laminate design-space generator (symmetric,
  balanced ±45°, allowed angles only, 8-40 total plies),
- feasibility evaluation (FI recorded for every candidate, including
  infeasible ones),
- deterministic minimum-mass selection with an explicit tie-break rule,
- composite barrel mass,
- a barrel-only comparison against the Session 2 Al/Ti barrel results,
- a Markdown sizing report.

**Still not in this session**: composite dome sizing, COPV liner
mechanics, buckling, fatigue, cryogenic knockdowns, progressive
failure, and — critically — **no full-tank Al-vs-Ti-vs-composite
comparison**, since composite dome mass is not modeled yet. This
session's comparison is explicitly barrel-only.

All 209 tests from Sessions 1-4 remain unchanged and passing.

## Session 6 scope

The Session 5 winner (28 plies, 3.500 mm, 26.39 kg, Maximum Stress
FI ≈ 0.951) is matrix-dominated and close to the failure boundary. This
session checks whether that sizing conclusion survives when stress-
**interaction** failure criteria are added, using the Session 4/5
mechanics **unchanged**:

- Tsai-Hill and Tsai-Wu ply failure criteria, alongside (not replacing)
  Maximum Stress,
- the documented, overridable Tsai-Wu F12 interaction-coefficient
  assumption,
- re-evaluation of the exact Session 5 winner under all three criteria,
- the exact Session 5 design search rerun under all three criteria,
  with a new, stricter "multi-criterion feasible" concept alongside
  (not replacing) the Session 5 Maximum-Stress-only feasibility,
- a new deterministic multi-criterion minimum-mass selection,
- an updated barrel-only comparison against Session 2 Al/Ti results,
- an updated sizing report that preserves the Session 5 result as a
  reference.

**Still not in this session**: composite dome sizing, COPV liner
mechanics, buckling, fatigue, cryogenic knockdowns, progressive
damage, and no full-tank comparison. The design space, pressure case,
material properties, and mass model are all unchanged from Session 5.

All 228 tests from Sessions 1-5 remain unchanged and passing.

## Session 7 scope

This session builds a preliminary, physically defensible **composite
hemispherical dome membrane model**, reusing the Session 4-6 CLT
mechanics entirely unchanged. It is mechanics and verification only —
no dome sizing or optimization, and no full-tank comparison. It adds:

- a local dome tangent-plane coordinate convention (meridional /
  circumferential) mapped onto the existing laminate x-y axes,
- spherical membrane resultants (`Nm = Nc = p*r/2`), kept in a
  dedicated module separate from the barrel resultants,
- a `DomeAnalysisResult` structure bundling stacking sequence, ply
  count, thickness, resultants, strains, and all three (Maximum
  Stress, Tsai-Hill, Tsai-Wu) governing failure results,
- verification tests (equal resultants, scaling, barrel-vs-dome
  relationship, 0°/90° swap symmetry, balanced ±45° cancellation,
  multi-criterion consistency, resultant back-substitution),
- a representative sanity case over three fixed, non-optimized
  laminates (`[0/90]s`, `[45/-45]s`, `[0/45/-45/90]s`).

**Still not in this session**: composite dome sizing/optimization,
liner/COPV mechanics, filament-winding geometry, buckling, fatigue,
cryogenic knockdowns, progressive damage, and no full-tank
Al-vs-Ti-vs-composite comparison. The verified Session 4-6 barrel
equations and search space are entirely unchanged.

All 259 tests from Sessions 1-6 remain unchanged and passing.

## Session 8 scope

This session sizes the composite hemispherical domes using the
Session 7 local membrane model (unchanged), under all three verified
failure criteria (Maximum Stress, Tsai-Hill, Tsai-Wu). It adds:

- a bounded dome laminate design space, reusing (not duplicating) the
  barrel's composition-based candidate generator with a dome-specific,
  empirically justified ply-count range,
- an idealized composite dome shell mass model (`md = rho*4*pi*r^2*t`),
- a multi-criterion dome sizing search and deterministic selection,
- an explicit numerical investigation of orientation sensitivity under
  equal-biaxial dome loading (a genuinely elegant finding — see below),
- a dome-only comparison against the Session 3 metallic dome results,
- an updated sizing report.

**Still not in this session**: liner/COPV load sharing, geodesic
winding optimization, polar reinforcement, buckling, fatigue,
cryogenic effects, progressive damage, and — critically — **barrel and
dome masses are not combined into a full-pressure-shell comparison**.
The Session 7 dome resultant equations and CLT implementation are
entirely unchanged.

All 279 tests from Sessions 1-7 remain unchanged and passing.

## Session 9 scope

This session combines the independently verified metallic (Session
2-3) and composite (Session 5-6 barrel, Session 8 dome) full-shell
results into ONE consistent comparison, using exactly the same tank
geometry and pressure requirement. No prior-session numbers are
hard-coded — every value is **recomputed through the existing,
unchanged APIs**. It adds:

- a common comparison structure (`ConceptComparisonResult`) covering
  Al 2219-T87, Ti-6Al-4V, and the composite concept,
- an independently-sized composite full-shell result
  (`CompositeFullShellResult`: barrel and domes keep their own layup,
  thickness, and governing FIs — never forced into one scalar),
- the actual computed final ranking (not inferred from barrel-only
  results),
- barrel/dome mass-fraction contribution analysis for all three
  concepts,
- a composite-dome marginality/robustness observation (not a
  redesign),
- corrected Tsai-Hill/F12 wording (see "Composite dome marginality"
  below) — Tsai-Hill does not depend on the Tsai-Wu F12 assumption; the
  two are separate modeling uncertainties.

**Still not in this session**: liners, bosses/fittings, buckling,
fatigue, cryogenic knockdowns, progressive damage, geodesic winding
optimization, new material systems, and final GitHub publication. All
Session 1-8 subsystem equations, sizing searches, and verified results
remain entirely unchanged.

All 307 tests from Sessions 1-8 remain unchanged and passing.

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

## Composite barrel membrane mechanics (Session 4)

Implemented in `src/tankwall/composite/`, kept structurally separate
from the metallic model — the two share only high-level concepts (tank
geometry, pressure requirement), never structural equations.
**Architectural note:** this CLT implementation is a clean-room
implementation written entirely within STM-03; it does not import or
path-reference any other local/sibling project, so this repository
remains independently reproducible.

### Composite coordinate convention

```
global x  = tank axial (longitudinal) direction
global y  = tank circumferential (hoop) direction
material 1 = ply fiber direction
material 2 = in-plane transverse direction
```

Ply angle `theta` is measured from global **+x toward +y** (standard
counter-clockwise-positive rotation from the axial axis to the fiber
axis). Vector ordering used throughout, with **engineering shear
strain** (`gamma = 2 * tensor shear strain`):

```
strain:  [eps_x, eps_y, gamma_xy]^T   (global)   /  [eps1, eps2, gamma12]^T (material)
stress:  [sigma_x, sigma_y, tau_xy]^T (global)   /  [sigma1, sigma2, tau12]^T (material)
resultant: [Nx, Ny, Nxy]^T, units N/m
```

### Pressure-induced membrane resultants

Thickness-independent force-per-unit-length quantities — the correct
inputs to CLT (as opposed to the metallic membrane *stresses*, which
already divide by thickness):

```
Nx  = p * r / 2      (axial)
Ny  = p * r          (hoop)
Nxy = 0               (axisymmetric pressure-only baseline)
```

`Ny = 2 * Nx` always, for the same underlying physics as the metallic
hoop/longitudinal stress ratio — computed here as a separate,
thickness-independent quantity in `composite/resultants.py`.

### CLT membrane formulation

Orthotropic reduced stiffness (material axes), with
`nu21 = nu12 * E2 / E1`:

```
Q11 = E1 / (1 - nu12*nu21)     Q22 = E2 / (1 - nu12*nu21)
Q12 = nu12*E2 / (1 - nu12*nu21)     Q66 = G12
```

transformed to global axes for ply angle `theta` (`Qbar`, verified at
0°/90°/±45° — see `tests/test_composite_stiffness.py`), then summed
over the stacking sequence into the laminate **extensional matrix**
(membrane-only; no B/D bending matrices are implemented, since the
barrel analysis has no curvature):

```
A_ij = sum_k Qbar_ij^(k) * t_k
N = A @ eps0                    (solved via numpy.linalg.solve)
```

Ply stresses are recovered by transforming the shared membrane strain
`eps0` into each ply's material axes, then applying that ply's own
(untransformed) Q:

```
[eps1, eps2, gamma12] = T(theta) @ [eps_x, eps_y, gamma_xy]
[sigma1, sigma2, tau12] = Q @ [eps1, eps2, gamma12]
```

Because this session is membrane-only, `eps0` is constant through the
laminate thickness — every ply shares it. This stops being true once
bending or curved-shell (dome) effects are introduced later.

### Maximum Stress failure criterion

Only Maximum Stress is implemented this session (no Tsai-Wu/Tsai-Hill),
to keep the mechanics foundation transparent:

```
r1  = sigma1/Xt  (sigma1 >= 0)   or  |sigma1|/Xc  (sigma1 < 0)
r2  = sigma2/Yt  (sigma2 >= 0)   or  |sigma2|/Yc  (sigma2 < 0)
r12 = |tau12| / S
FI_max = max(r1, r2, r12)          failure predicted at FI >= 1
```

### Composite barrel sanity case

Reuses the exact Session 1-3 tank inputs: r = 0.5 m, MEOP = 2.0 MPa,
burst factor = 1.5 → burst pressure = 3.0 MPa, giving
`Nx = 750,000 N/m`, `Ny = 1,500,000 N/m`. One illustrative carbon/epoxy
UD lamina (`composite/material_database.py`) in a symmetric, balanced,
quasi-isotropic-type `[0/45/-45/90]_s` stack (8 plies, 1.0 mm total):

Run `python examples/composite_barrel_sanity_case.py` to reproduce:
membrane strain of order 0.5-2.3%, with the governing first-ply-failure
mode being **transverse tension in the 0° plies** (matrix-dominated
failure, FI ≈ 5 — i.e. this illustrative 8-ply stack is far too thin
to survive this pressure/radius). **This is not a sized laminate** —
the ply count was not tuned to pass; the point of this session is to
exercise and verify the mechanics chain, not to produce a passing
design. Composite laminate sizing/optimization and any
Al-vs-Ti-vs-composite mass comparison are explicitly deferred to a
later session.

**Limitation:** this is cylindrical composite barrel membrane mechanics
only — no composite domes, no COPV liner interaction, no bending, no
buckling, no fatigue, no environmental knockdowns.

## Composite barrel laminate sizing (Session 5)

Uses the Session 4 CLT mechanics **unchanged** to search for a
minimum-mass laminate. Implemented in
`src/tankwall/composite/barrel_sizing.py`.

### Design space

- **Allowed angles:** 0°, +45°, −45°, 90° only (the same set exercised
  in Session 4).
- **Symmetric:** every laminate is built as a half-stack mirrored about
  its own end.
- **Balanced ±45°:** the half-stack always contains an equal count of
  +45° and −45° plies, so the mirrored full laminate does too — enforced
  by construction, not filtered after the fact.
- **Bounded ply count:** total ply count in **[8, 40]** (even values
  only). The lower bound matches the Session 4 sanity-case thickness
  (1.0 mm); the upper bound (5.0 mm at the illustrative 0.125 mm ply
  thickness) was large enough for feasible designs to emerge for this
  pressure/radius while keeping the search small and transparent — 933
  candidates for this material, each a trivial 3×3 linear solve.

A composition is fully described by its half-stack ply counts
`(half_n0, half_n45, half_n90)` (half_n45 doubles as the −45° count).
Candidates are generated **by composition**, not by ply order, because
for this pure membrane problem the extensional matrix A is a
thickness-weighted sum over plies and is therefore **order-independent
for a fixed composition** — this is not assumed silently; it is
verified explicitly in `tests/test_composite_barrel_sizing.py` by
building two differently-ordered laminates with the same composition
and confirming identical A, membrane strain, and governing FI.

### Feasibility and selection

Every candidate is built, solved, and assessed against Maximum Stress;
the governing ply/mode/FI is recorded **even for infeasible
candidates** (no early discarding). A candidate is feasible only if
`FI_max < 1`. Among feasible candidates, the **minimum barrel mass**
is selected, with a deterministic tie-break (applied only on an exact
mass tie): (1) lowest FI, (2) then highest hoop stiffness A22, (3) then
lexicographic composition ordering — so iteration order never decides
the winner.

### Composite barrel mass

```
t_laminate = sum_k t_k
m_barrel   = rho * (2*pi*r*L) * t_laminate
```

Single-material laminates only — a laminate with more than one
distinct ply density is explicitly rejected (`ValueError`), not
silently averaged.

### Selected result (representative case, same inputs as Sessions 1-4)

For r = 0.5 m, L = 1.5 m, burst pressure = 3.0 MPa, the illustrative
carbon/epoxy UD material, searching 933 candidates in [8, 40] plies:

- **152 candidates feasible** (FI < 1)
- **Selected:** `[45₆/−45₆/90₂]s` — 12×(+45°), 12×(−45°), 4×(90°), 0×(0°)
  — **28 plies, 3.500 mm** total thickness
- **Barrel mass: 26.39 kg**
- **Governing:** ply 0 (+45°), transverse-tension, **FI = 0.951**

Run `python examples/composite_barrel_sizing.py` to reproduce this and
generate `reports/composite_barrel_sizing_report.md`.

### Barrel-only comparison vs Session 2 metallic results

| Candidate | thickness (mm) | mass (kg) |
|---|---|---|
| Composite (this session) | 3.500 | 26.39 |
| Al 2219-T87 (Session 2) | 3.571 | 47.80 |
| Ti-6Al-4V (Session 2) | 1.579 | 32.96 |

The selected composite barrel is **21.41 kg lighter than Al 2219-T87**
and **6.57 kg lighter than Ti-6Al-4V**, on a barrel-only basis.

**This is not yet a full-tank result** — composite dome mass is not
modeled in this session, so no Al-vs-Ti-vs-composite *tank* mass
conclusion is valid until a composite dome model exists.

### Engineering interpretation

Under the stated coordinate convention, `Ny = 2*Nx`, so the hoop
direction carries twice the membrane resultant of the axial direction
— naively favoring 90° (hoop-aligned fiber) content. However, the
actual selected composition has **zero 0° plies and no 90° plies
dominating** — instead it is dominated by balanced ±45° content with a
modest 90° fraction. This is because a 90°-heavy laminate would leave
the axial (x) direction stiff only in the matrix-dominated transverse
(2) direction of those plies, which has low strength (`Yt`) and governs
almost immediately; ±45° plies contribute substantial stiffness in
**both** global directions simultaneously (their transformed Qbar11
and Qbar22 are equal) while also carrying shear, which reduces the
peak transverse stress that would otherwise concentrate in any single
fiber family. The 90° content still helps carry hoop load and improves
the balance further. The governing failure mode is transverse-tension
matrix cracking, not fiber failure — consistent with matrix-dominated
failure typically governing composite pressure vessels before fiber
strength is reached.

**This is not a claim of a real, certified filament-wound
architecture** — it is the numerically selected composition for this
illustrative material and idealized membrane search only.

## Composite barrel failure-criterion sensitivity (Session 6)

Implemented in `src/tankwall/composite/failure.py` (extended) and
`barrel_sizing.py` (extended). Maximum Stress (Session 4) is
**unchanged**; Tsai-Hill and Tsai-Wu are added alongside it.

### Tsai-Hill convention

```
X = Xt if sigma1 >= 0 else Xc      Y = Yt if sigma2 >= 0 else Yc
FI_TH = (sigma1/X)^2 - (sigma1*sigma2)/X^2 + (sigma2/Y)^2 + (tau12/S)^2
```

The common engineering (Azzi-Tsai-Hill-style) form, with the
sign-appropriate strength chosen exactly as Maximum Stress does, and
the cross term denominator using `X^2` only (the standard
simplification of Hill's anisotropic yield criterion for ply-level
use). FI < 1 passes. **Tsai-Hill does not identify a distinct physical
failure mode** (fiber vs. matrix vs. shear) — it is a scalar
interaction index only.

### Tsai-Wu convention and F12 assumption

```
F1 = 1/Xt - 1/Xc      F2 = 1/Yt - 1/Yc
F11 = 1/(Xt*Xc)       F22 = 1/(Yt*Yc)      F66 = 1/S^2
FI_TW = F1*s1 + F2*s2 + F11*s1^2 + F22*s2^2 + F66*t12^2 + 2*F12*s1*s2
```

**F12** cannot be derived from Xt/Xc/Yt/Yc/S alone — it requires
biaxial test data this project does not have. The default
`F12 = -0.5*sqrt(F11*F22)` is used as a **documented, overridable
assumption** (`tsai_wu_coefficients(material, F12=...)` and every
Tsai-Wu function accept an explicit override) — it is **not**
experimentally validated for the illustrative material used here.

### Session 5 winner re-evaluated under all three criteria

The unchanged Session 5 winner (`[45₆/−45₆/90₂]s`, 28 plies, 3.500 mm,
26.39 kg):

| Criterion | FI | Result |
|---|---|---|
| Maximum Stress | 0.951 | PASS |
| Tsai-Hill | 1.320 | **FAIL** |
| Tsai-Wu | 1.124 | **FAIL** |

The Session 5 winner does **not** remain feasible once interaction
criteria are considered — confirming the concern that a matrix-
dominated Maximum Stress result close to FI = 1 is sensitive to
whether stress interaction is modeled.

### Multi-criterion sizing search

The exact Session 5 design search (same 933 candidates, same
material/geometry/pressure) is rerun, evaluating all three criteria
per candidate. Two feasibility concepts are kept distinct:

- **Maximum-Stress-only feasible** (Session 5, unchanged): `FI_MS < 1`
  — 152 candidates.
- **Multi-criterion feasible** (Session 6, new, stricter): `FI_MS < 1`
  AND `FI_TH < 1` AND `FI_TW < 1` — **135 candidates** (a subset).

Selection tie-break (applied only on an exact mass tie): (1) minimum
mass, (2) lowest `max(FI_MS, FI_TH, FI_TW)`, (3) lowest Tsai-Wu FI,
(4) lexicographic composition ordering.

### Session 5 vs. Session 6 winner comparison

| Winner | plies | thickness (mm) | mass (kg) | FI_MS | FI_TH | FI_TW |
|---|---|---|---|---|---|---|
| Session 5 (MS-only) | 28 | 3.500 | 26.39 | 0.951 | 1.320 | 1.124 |
| Session 6 (multi-criterion) | 32 | 4.000 | 30.16 | 0.851 | 0.864 | 0.766 |

Selected multi-criterion laminate: `[45₆/−45₆/90₄]s` — same balanced
±45° content (12/12) as the Session 5 winner, but **90° content
doubled (4 → 8 plies)**. Mass penalty for requiring all three
criteria: **+3.77 kg** (+4 plies, +0.5 mm) — about a 14% mass increase
over the Maximum-Stress-only result.

Run `python examples/composite_barrel_failure_sensitivity.py` to
reproduce this and regenerate `reports/composite_barrel_sizing_report.md`
(the Session 5 result is preserved inside it as a reference section;
`examples/composite_barrel_sizing.py` still reproduces Session 5 on its
own, unchanged, into a separate report file).

### Updated barrel-only comparison vs Session 2 metallic results

| Candidate | thickness (mm) | mass (kg) |
|---|---|---|
| Composite (Session 6, multi-criterion) | 4.000 | 30.16 |
| Al 2219-T87 (Session 2) | 3.571 | 47.80 |
| Ti-6Al-4V (Session 2) | 1.579 | 32.96 |

The multi-criterion composite barrel is still **17.64 kg lighter than
Al 2219-T87** and **2.80 kg lighter than Ti-6Al-4V**, on a barrel-only
basis — though the margin over titanium has narrowed substantially
(from 6.57 kg under Maximum-Stress-only sizing to 2.80 kg). **Still not
a full-tank result** — composite dome mass remains unmodeled.

### Engineering interpretation

Yes, the interaction criteria materially change the sizing conclusion:
the Session 5 winner is infeasible under both Tsai-Hill and Tsai-Wu,
and a heavier laminate (+14% mass) is required to pass all three. This
is consistent with the Session 5 result being matrix-dominated (governed
by transverse tension) and close to FI = 1 — a state where the combined
(sigma1, sigma2, tau12) stress vector, while individually within each
allowable under Maximum Stress, still produces meaningful sigma1-sigma2
interaction terms that Tsai-Hill and Tsai-Wu penalize but Maximum
Stress cannot see (Maximum Stress has no cross terms). The winning
composition's orientation distribution shifts toward more 90° (hoop-
aligned) content while keeping the ±45° balance fixed, which reduces
the peak transverse stress state that drives the interaction terms.

**Tsai-Wu is not being claimed as "more accurate."** It is a different
phenomenological interaction criterion, and its result here still
depends on the assumed (unvalidated) F12 coefficient — a different F12
choice could shift the Tsai-Wu FI and, in principle, the selected
composition. This sensitivity is a property of the model, not a
resolved question in this session.

## Composite dome membrane mechanics (Session 7)

Implemented in `src/tankwall/composite/dome_resultants.py` (new) and
`dome_analysis.py` (new). All CLT mechanics (`Q`, `Qbar`, laminate `A`,
`solve_membrane_strain`, ply stress recovery, and all three failure
criteria) are **reused verbatim from Sessions 4-6** — no dome-specific
copies of any of that code exist.

### Dome local coordinate convention

The dome surface is curved, but this preliminary model treats each
local surface patch through membrane resultants evaluated in its own
flat tangent plane — it does **not** solve the full spatially varying
filament-orientation problem over the dome surface. At any point:

```
local "1" = meridional direction     (pole-to-equator, along a great circle)
local "2" = circumferential direction (around a parallel of latitude)
```

These map onto the **same** laminate x-y axes already used for the
barrel: `laminate x <-> meridional (Nm plays the role of Nx)`,
`laminate y <-> circumferential (Nc plays the role of Ny)`. Ply angle
keeps the same sign convention (measured from local x toward local y).

### Spherical membrane resultants

```
Nm = Nc = p * r / 2       Nxy(dome) = 0
```

For r = 0.5 m, burst pressure = 3.0 MPa: **Nm = Nc = 750,000 N/m**.
Relationship to the barrel resultants (same p, r):

```
N_dome = Nx,barrel = Ny,barrel / 2
```

verified numerically in `tests/test_composite_dome_resultants.py`.

### Local CLT treatment

For a fixed dome laminate, `N = [Nm, Nc, 0]^T` is solved against the
laminate's own `A` matrix exactly as for the barrel:
`eps0 = solve_membrane_strain(A, [Nm, Nc, 0])`, then ply stresses and
all three failure criteria are recovered with the unchanged Session
4-6 functions. `DomeAnalysisResult` bundles stacking sequence, ply
count, thickness, `Nm`/`Nc`, `eps0`, and the governing Maximum Stress /
Tsai-Hill / Tsai-Wu results. No sizing or optimization is performed.

### Representative fixed-layup sanity cases

Three simple, non-optimized, symmetric/balanced stacks, all under
Nm = Nc = 750,000 N/m:

| Layup | plies | t (mm) | eps_m | eps_c | FI_MS | FI_TH | FI_TW | Governing |
|---|---|---|---|---|---|---|---|---|
| `[0/90]s` | 4 | 0.500 | 0.01911 | 0.01911 | 5.000 | 28.06 | 8.619 | ply 0 (0°, transverse-tension) |
| `[45/-45]s` | 4 | 0.500 | 0.01911 | 0.01911 | 5.000 | 28.06 | 8.619 | ply 0 (45°, transverse-tension) |
| `[0/45/-45/90]s` | 8 | 1.000 | 0.00955 | 0.00955 | 2.500 | 7.014 | 2.978 | ply 0 (0°, transverse-tension) |

Run `python examples/composite_dome_sanity_case.py` to reproduce. None
of these are sized to pass — they are far too thin at this pressure,
exactly like the Session 4 barrel sanity case. A notable result: the
`[0/90]s` and `[45/-45]s` stacks produce **numerically identical**
strains and failure indices. This is a genuine consequence of
equal-biaxial loading: when `eps_m == eps_c` and shear is zero, the
strain-transformation equations reduce to the SAME material-axis strain
`(eps, eps, 0)` regardless of ply angle — so every ply in such a
laminate sees an identical material stress state, independent of its
orientation. This is a special property of the dome's equal-biaxial
load state and does not hold for the barrel's hoop-dominated loading
(confirmed by `test_anisotropic_dome_laminate_does_not_force_exact_equal_strain`,
which shows an asymmetric 0/90 mix breaks the equality).

### Barrel-vs-dome load-state interpretation

```
Cylinder:  Ny = p*r,       Nx = p*r/2     (hoop dominates, 2:1)
Sphere:    N1 = N2 = p*r/2                 (equal biaxial)
```

The barrel's hoop direction carries twice its axial resultant, which is
why the Session 5-6 barrel search favored heavy hoop-aligned (90°)
content. The dome has **no such directional preference** — both
in-plane directions carry the identical resultant, so there is no
inherent membrane-load reason to favor 0°, 90°, or ±45° content the way
the barrel does. **This does not mean any particular dome layup is
optimal** — orientation choice for the dome will instead be driven by
other considerations (e.g. shear capability, manufacturability,
matrix-dominated transverse strength margin) not modeled to a
sizing-relevant degree in this session.

### Modeling limitations

This is a **local, single-patch membrane model**. It does **not**
model: geodesic filament paths, changing fiber angle over the dome
surface, thickness build-up near polar openings, bosses/polar
openings, winding-process constraints, liner/load-sharing effects,
local bending, or dome-to-cylinder junction effects. These matter for
a real composite pressure vessel dome; this model is a preliminary
structural comparison layer only, not a certification-grade or even a
sizing-grade dome model.

## Composite dome sizing (Session 8)

Implemented in `src/tankwall/composite/dome_sizing.py`. Reuses the
Session 5 barrel candidate generator (`generate_barrel_candidates`)
and `build_laminate` directly — the enumeration logic (allowed angles,
symmetry, balance, ply-count bounds) is not barrel-specific; only the
applied load (via `dome_analysis.py`, unchanged from Session 7)
differs.

### Design space and range justification

Same angle set (0°, +45°, −45°, 90°), symmetric, balanced ±45°,
allowed angles only. **Ply-count range: [8, 24]** (even values) — not
assumed equal to the barrel's [8, 40]. An initial, deliberately
narrower attempt at **[8, 20]** plies was tried first and found **zero**
multi-criterion-feasible candidates (0 of 148); the range was then
revised to **[8, 24]**, which contains the first feasible candidates
(15 of 239) and — confirmed empirically up to 40 plies — the exact
same minimum-mass winner as much wider ranges, so [8, 24] already
contains the true minimum and is kept small and transparent.

### Permutation equivalence (verified for the dome, not assumed from the barrel)

`A_ij = sum_k Qbar_ij^(k) * t_k` is order-independent for a fixed
composition regardless of which resultants it is later solved against
— but this is verified explicitly **under the dome load** in
`tests/test_composite_dome_sizing.py::test_permutation_equivalence_holds_under_dome_load`,
not assumed by analogy to the Session 5 barrel test.

### Idealized dome mass model

```
A_d = 4*pi*r^2                    (two hemispheres = one sphere)
m_dome = rho * A_d * t_laminate    (single-material laminate)
```

Named an **idealized composite dome shell mass** — not a complete COPV
dome mass — because it excludes liner, bosses, polar buildup, winding
overlap, and junction reinforcement.

### Selection

Minimum mass among candidates passing **all three criteria**
(`FI_MS < 1` AND `FI_TH < 1` AND `FI_TW < 1`). Deterministic tie-break
(only on an exact mass tie): (1) lowest `max(FI_MS, FI_TH, FI_TW)`,
(2) lowest Tsai-Wu FI, (3) lexicographic composition ordering.

### Selected idealized composite dome (representative case)

For r = 0.5 m, burst pressure = 3.0 MPa (Nm = Nc = 750,000 N/m), 239
candidates searched, 27 Maximum-Stress-only feasible, **15
multi-criterion feasible**:

- **Selected:** `[0₅/90₆]s` — 10×(0°), 0×(±45°), 12×(90°) — **22 plies,
  2.750 mm**
- **Idealized dome mass (both domes): 13.823 kg**
- **Maximum Stress FI = 0.9552**, **Tsai-Hill FI = 0.9981**, **Tsai-Wu
  FI = 0.8216** — governing ply 5 (90°), transverse-tension in all
  three criteria.

Run `python examples/composite_dome_sizing.py` to reproduce and
generate `reports/composite_dome_sizing_report.md`.

### Dome-only comparison vs Session 3 metallic results (idealized)

| Candidate | dome thickness (mm) | dome mass (kg) |
|---|---|---|
| Composite (Session 8) | 2.750 | 13.823 |
| Al 2219-T87 (Session 3) | 1.786 | 15.932 |
| Ti-6Al-4V (Session 3) | 0.789 | 10.987 |

The composite dome is **2.11 kg lighter than the Al 2219-T87 domes**
but **2.84 kg heavier than the Ti-6Al-4V domes** — unlike the barrel
(Session 5-6), where composite beat both metals. **This is a dome-only
idealized comparison; barrel and dome masses are not summed here.**

### Orientation sensitivity of the dome design

Because `Nm = Nc` (equal biaxial loading, zero shear), the standard CLT
invariant decomposition gives `Qbar11(theta) + Qbar12(theta) = (U1+U4)
+ U2*cos(2*theta)` — the quartic (`cos4theta`) term cancels exactly.
Consequently `eps_m = eps_c = N / (A11 + A12)` depends only on the
thickness-weighted average of `cos(2*theta)`, which is **zero** for
any of: an all-±45° laminate, an EQUAL-thickness 0°/90° laminate, or a
quasi-isotropic mix of both. This produces a striking, verified result:

> **`[0/90]`-balanced, all-±45°, and quasi-isotropic laminates of equal
> thickness are mechanically IDENTICAL under this load** — same strain,
> same per-ply material stress (every ply sees an angle-independent
> `(eps, eps, 0)` state), same scalar failure index for all three
> criteria — confirmed numerically in
> `tests/test_composite_dome_orientation_sensitivity.py`.

**This does not mean "orientation never matters."** An **unequal**
0°-vs-90° mix breaks the `A11 = A22` condition, makes per-ply stress
angle-dependent, and changes the failure index — for better *or*
worse depending on the direction of the imbalance (verified: shifting
from an equal 5/5 split toward 5-zero/6-ninety improves feasibility,
while shifting further to 4-zero/7-ninety at the same total ply count
makes it worse). This is exactly why the Session 8 winner
(`half_n0=5, half_n90=6`) is a **deliberately, slightly asymmetric**
0°/90° composition with **zero ±45° content** — not the "obvious"
symmetric or quasi-isotropic answer. The accurate statement is: *the
applied load has no preferred in-plane direction, but a laminate can
still exploit a small directional asymmetry to reduce its governing
(transverse-tension) stress relative to the symmetric baseline.*

### Engineering interpretation

Barrel loading (`Ny = p*r`, `Nx = p*r/2`, 2:1 hoop dominance) rewards
hoop-aligned (90°) content specifically because one direction carries
twice the other. Dome loading (`N1 = N2 = p*r/2`, equal biaxial) has no
such asymmetry, so — as shown above — broad families of orientation are
mechanically equivalent, and it takes a small, deliberate 0°/90°
imbalance (not ±45° content) to out-perform the symmetric baseline for
this material. Both Maximum Stress and Tsai-Hill are nearly coincident
at the selected design (0.955 vs 0.998) while Tsai-Wu has more margin
(0.822) — the interaction criteria do **not** add meaningful thickness
beyond Maximum Stress here, unlike the barrel case (Session 6), where
Tsai-Hill/Tsai-Wu forced a real design change. The composite dome
beats the aluminum dome but not the titanium dome on this idealized
basis — a materially different conclusion from the barrel, where
composite beat both metals. **Real wound dome mass may differ
substantially** from this idealized figure because of polar openings,
continuously varying fiber angle (geodesic paths), overlap/buildup near
the pole, bosses, and other manufacturing constraints not modeled here.

## Full pressure-shell material trade (Session 9)

Implemented in `src/tankwall/full_shell_comparison.py`. Combines the
independently verified metallic full-shell results (Session 2-3) and
composite barrel (Session 5-6) + dome (Session 8) sizing results into
one common comparison — every number below is **recomputed through the
existing APIs**, not hard-coded, and regression-tested against the
documented Session 3/6/8 values.

### Common comparison basis

All three concepts use the **identical** tank geometry (r = 0.5 m,
L = 1.5 m, hemispherical domes at the same radius) and pressure
requirement (MEOP = 2.0 MPa, burst factor = 1.5 → burst pressure =
3.0 MPa), and report mass against the **same** internal volume
(1.7017 m³). Metallic concepts are sized with the Session 2-3
ultimate-at-burst thin-wall convention; the composite concept is sized
with the Session 5-8 multi-criterion (Maximum Stress AND Tsai-Hill AND
Tsai-Wu) first-ply CLT search. **This is a consistent external
requirement basis, not an identical certification basis** — the two
constitutive/failure models are fundamentally different.

### Comparison result

| Concept | barrel (kg) | dome (kg) | total (kg) | f_barrel | f_dome | m/V (kg/m³) | Δ vs lightest (kg) |
|---|---|---|---|---|---|---|---|
| Al 2219-T87 | 47.797 | 15.932 | 63.730 | 0.750 | 0.250 | 37.45 | +19.780 |
| Ti-6Al-4V | 32.962 | 10.987 | 43.949 | 0.750 | 0.250 | 25.83 | 0.000 |
| Composite | 30.159 | 13.823 | 43.982 | 0.686 | 0.314 | 25.85 | +0.033 |

Run `python examples/full_pressure_shell_material_trade.py` to
reproduce and generate
`reports/full_pressure_shell_comparison_report.md`.

**Final ranking (actual computed masses, not inferred from the
barrel-only result): Ti-6Al-4V is lightest at 43.949 kg.** Al 2219-T87
is 19.780 kg (+45.0%) heavier. The composite is 0.033 kg (+0.08%)
heavier than titanium — **a virtual tie**, well within the precision of
this idealized model. **The composite barrel's decisive advantage over
both metals (Session 5-6) is almost entirely erased once the domes are
included**: the composite dome (13.823 kg) is heavier than the titanium
dome (10.987 kg) by 2.836 kg, which nearly cancels the composite
barrel's 2.803 kg advantage over the titanium barrel.

### Contribution (mass-fraction) analysis

Both metallic concepts reproduce the fixed geometric 75/25 barrel/dome
split established in Session 3 (a consequence of `t_dome =
0.5*t_barrel,hoop` combined with this tank's r/L geometry — independent
of material). **The composite does NOT reproduce this split**
(68.6% barrel / 31.4% dome) because its barrel and dome are sized
independently against genuinely different load states (`Ny = 2*Nx`
hoop-dominated barrel vs. `Nm = Nc` equal-biaxial dome) using different
optimal fiber orientations, rather than inheriting one fixed thickness
ratio from a single membrane equation the way the isotropic metals do.

### Composite selected layups (independently sized, not shared)

- **Barrel:** `[45₆/−45₆/90₄]s`, 32 plies, 4.000 mm, 30.159 kg —
  FI_MS=0.851, FI_TH=0.864, FI_TW=0.766
- **Domes:** `[0₅/90₆]s`, 22 plies, 2.750 mm, 13.823 kg —
  FI_MS=0.955, FI_TH=0.998, FI_TW=0.822

### Composite dome marginality

**Corrected wording** (superseding an earlier, imprecise Session 8
characterization): the selected dome's **Tsai-Hill FI (0.998) is the
near-boundary criterion** — not Tsai-Wu. **Tsai-Hill does not depend on
the Tsai-Wu F12 interaction-coefficient assumption at all** (F12 only
appears in the Tsai-Wu formula); these are two separate modeling
uncertainties and must not be conflated. The selected dome should be
described as **marginal with respect to the assumed material
strengths, load, and model inputs generally** — changes to material
strengths, pressure, or geometry could alter feasibility. Changing F12
would only affect the (currently non-critical, FI=0.822) Tsai-Wu
margin, not the governing Tsai-Hill result.

As a robustness observation (not a redesign — the selected optimum is
unchanged), the next-heavier multi-criterion-feasible dome candidate in
the same search results is an all-±45° laminate, `[45₆/−45₆]s` at
24 plies, 15.080 kg (+1.257 kg over the selected design) — but with a
substantially larger margin (worst-criterion FI drops from 0.998 to
0.833). This shows the cost of moving away from the near-boundary
design without recommending that move.

### Engineering interpretation

- **Lightest concept:** Ti-6Al-4V (43.949 kg), by a margin of only
  0.033 kg (0.08%) over the composite — effectively a tie given the
  idealized nature of this model.
- **Does the composite barrel advantage survive the domes?** No —
  barely. The composite barrel alone beats both metals decisively, but
  the composite dome is heavier than the titanium dome, which erases
  nearly all of that advantage once both regions are summed.
- **Which region drives the composite total?** The barrel still
  dominates (68.6%), but by a meaningfully smaller margin than the
  metals' fixed 75%, because the composite dome is proportionally
  heavier for this material and design space.
- **Why does composite behave differently barrel vs. dome?** The
  barrel's 2:1 hoop-dominant load lets a fiber-optimized layup
  (±45°/90°-heavy, minimal 0°) exploit directional strength
  efficiently; the dome's equal-biaxial load has no such directional
  leverage (see "Orientation sensitivity" above), so the composite dome
  cannot out-perform titanium's very high specific strength by the same
  margin.
- **How close is the composite dome to its failure boundary?** Very
  close — Tsai-Hill FI = 0.998, essentially at the edge of feasibility
  under the assumed inputs.

This remains an **idealized pressure-shell comparison, not a complete
propellant-tank dry-mass comparison**. It excludes metallic/composite
joints, bosses/openings, plumbing interfaces, supports, a composite
liner (if required), polar buildup, winding overlap, local
reinforcement, dome-cylinder transition structure, buckling, fatigue,
cryogenic effects, and manufacturing knockdowns. These omissions may
affect the three concepts very differently (e.g. a composite liner or
boss reinforcement would add mass disproportionately to the composite
concept), so **this near-tie ranking is preliminary and could shift**
once those factors are addressed in later sessions.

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
    full_shell_comparison.py  # Session 9: common Al/Ti/composite full-shell comparison
    composite/                # Session 4-8: composite barrel + dome CLT membrane mechanics
        lamina.py              # CompositeLamina (orthotropic ply properties)
        material_database.py   # canonical composite lamina (carbon/epoxy UD)
        resultants.py           # axial/hoop barrel membrane resultants Nx, Ny
        dome_resultants.py       # spherical dome membrane resultants Nm, Nc
        stiffness.py             # reduced_stiffness_matrix Q, transformed_stiffness_matrix Qbar
        laminate.py               # Ply, Laminate, extensional_matrix A, solve_membrane_strain
        ply_stress.py             # transform_strain_to_material, recover_ply_stresses
        failure.py                 # Maximum Stress, Tsai-Hill, Tsai-Wu criteria
        mass.py                     # composite_barrel_mass, idealized_dome_shell_mass
        barrel_sizing.py             # Session 5-6: bounded design-space search + selection
        dome_analysis.py              # Session 7: local dome laminate membrane analysis
        dome_sizing.py                 # Session 8: bounded dome design-space search + selection
tests/                        # analytical verification tests
examples/sanity_case.py       # Session 1 mechanics sanity case
examples/metallic_material_trade.py  # Session 2 Al-vs-Ti barrel-only trade + sensitivity
examples/full_shell_material_trade.py  # Session 3 Al-vs-Ti complete pressure-shell trade
examples/composite_barrel_sanity_case.py  # Session 4 composite barrel CLT sanity case
examples/composite_barrel_sizing.py  # Session 5 composite barrel sizing search (historical)
examples/composite_barrel_failure_sensitivity.py  # Session 6 multi-criterion search + comparison
examples/composite_dome_sanity_case.py  # Session 7 composite dome membrane sanity case
examples/composite_dome_sizing.py  # Session 8 composite dome sizing search + comparison
examples/full_pressure_shell_material_trade.py  # Session 9 full Al/Ti/composite comparison
reports/composite_barrel_sizing_report.md  # Session 6 combined report (Session 5 preserved inside)
reports/composite_barrel_sizing_report_session5.md  # Session 5-only report (historical)
reports/composite_dome_sizing_report.md  # Session 8 dome sizing report
reports/full_pressure_shell_comparison_report.md  # Session 9 full-shell comparison report
```
