# tankwall — Propellant Tank Pressure-Shell Material Trade

A preliminary structural analysis comparing aluminum, titanium, and
carbon/epoxy composite as candidate materials for a cylindrical
propellant tank with hemispherical end domes, under internal pressure.

The repository implements thin-wall membrane mechanics for metallic
tanks and a from-scratch Classical Lamination Theory (CLT)
implementation for composite tanks, sizes both the cylindrical barrel
and the hemispherical domes for all three material concepts against
one common tank geometry and pressure requirement, and reports the
resulting idealized pressure-shell masses.

## Key result

<p align="center">
  <img src="figures/figure_1_full_shell_mass.png" alt="Full idealized pressure-shell mass comparison: Al 2219-T87, Ti-6Al-4V, and carbon/epoxy composite, showing barrel and dome contributions" width="640">
</p>

For the tank geometry and pressure case analyzed here:

| Concept | Barrel mass | Dome mass (×2) | **Total shell mass** |
|---|---|---|---|
| Al 2219-T87 | 47.80 kg | 15.93 kg | **63.73 kg** |
| Ti-6Al-4V | 32.96 kg | 10.99 kg | **43.95 kg** |
| Carbon/epoxy composite | 30.16 kg | 13.82 kg | **43.98 kg** |

**Under the assumptions of this idealized pressure-shell model,
titanium and the composite are effectively mass-equivalent (43.95 kg
vs. 43.98 kg — a 0.033 kg, 0.08% difference), while aluminum is
substantially heavier (+45%).** That 0.08% gap is far smaller than the
likely influence of effects this model omits (see
[Limitations](#limitations)) — it should not be read as "titanium
beats composite."

The near-tie is not a coincidence of rounding — it is a genuine
structural trade with two offsetting effects, and it is one of this
project's more interesting findings:

- **The composite barrel alone is decisively lighter** than either
  metal barrel (30.16 kg vs. 47.80 kg Al, 32.96 kg Ti) — a fiber layup
  aligned with the barrel's hoop-dominated load state (`Ny = 2·Nx`)
  outperforms both isotropic metals.
- **The composite domes are heavier than the titanium domes** (13.82 kg
  vs. 10.99 kg) — the domes carry an equal-biaxial load with no
  preferred fiber direction to exploit, so the composite's advantage
  there is much smaller and, against titanium specifically, negative.
- Summed together, these two effects very nearly cancel, leaving
  composite and titanium in a near-tie at the full-shell level.

## Table of contents

- [Tank geometry and pressure case](#tank-geometry-and-pressure-case)
- [Governing pressure-vessel mechanics](#governing-pressure-vessel-mechanics)
- [Metallic sizing methodology](#metallic-sizing-methodology)
- [Composite CLT methodology](#composite-clt-methodology)
- [Verification strategy](#verification-strategy)
- [Barrel sizing results](#barrel-sizing-results)
- [Dome sizing results](#dome-sizing-results)
- [Full pressure-shell trade](#full-pressure-shell-trade)
- [Composite dome robustness observation](#composite-dome-robustness-observation)
- [Limitations](#limitations)
- [Repository structure](#repository-structure)
- [Reproduction](#reproduction)
- [License](#license)

## Tank geometry and pressure case

One fixed geometry and pressure requirement is used for every material
concept in this repository:

| Parameter | Value |
|---|---|
| Internal radius, r | 0.5 m |
| Cylindrical barrel length, L | 1.5 m |
| Dome shape | Two hemispherical end caps, same radius as the barrel |
| MEOP | 2.0 MPa |
| Burst factor | 1.5 |
| **Burst (sizing) pressure** | **3.0 MPa** |
| Internal tank volume | 1.7017 m³ |

Pressures are differential internal pressure relative to the external
environment. The geometry is idealized (hemispherical domes only — no
ellipsoidal/torispherical shape, no polar openings); see
[Limitations](#limitations).

## Governing pressure-vessel mechanics

**Cylindrical barrel** (thin-wall membrane theory, closed ends):

```
hoop stress:          sigma_h = p*r/t
longitudinal stress:  sigma_l = p*r/(2*t)          (sigma_h = 2*sigma_l always)
```

**Hemispherical dome** (thin-wall spherical membrane theory — equal
biaxial):

```
spherical stress:     sigma_s = p*r/(2*t)
```

Both are inverted for required thickness at an allowable stress
`sigma_allow`, and a thin-wall applicability check (`r/t >= 10`, an
engineering rule of thumb, not a code boundary) is evaluated for every
metallic result.

## Metallic sizing methodology

Aluminum (Al 2219-T87) and titanium (Ti-6Al-4V) are sized on a single,
explicit **ultimate-at-burst** convention — this is a preliminary
engineering trade-study convention, **not a certification sizing
rule**:

```
p_size      = burst_factor * MEOP  =  3.0 MPa      (same for every material)
sigma_allow = ultimate_strength / design_factor     (design_factor = 1.0, same for every material)
```

Both materials use illustrative, order-of-magnitude representative
properties (not sourced/traceable design allowables — see
`src/tankwall/material_database.py`). Barrel thickness governs from
`max(hoop, longitudinal)`; dome thickness follows from the spherical
relation using the identical `sigma_allow`. Barrel and dome masses use
thin-shell formulas (`m = rho * area * t`), verified against exact
annular-cylinder / spherical-shell volumes.

## Composite CLT methodology

The composite side is a clean-room Classical Lamination Theory (CLT)
implementation (`src/tankwall/composite/`), independent of the metallic
mechanics, carrying the load chain:

```
internal pressure
    -> membrane resultants (barrel: Nx = p*r/2, Ny = p*r;  dome: Nm = Nc = p*r/2)
    -> laminate mid-plane strain, solved from N = A @ eps0
    -> ply stresses recovered in material (fiber/transverse) axes
    -> first-ply failure index: Maximum Stress, Tsai-Hill, and Tsai-Wu
```

- **Coordinates:** global x = axial/meridional, global y = hoop/circumferential;
  ply angle measured from +x toward +y; engineering shear strain
  throughout.
- **Laminate `A` matrix:** `A_ij = sum_k Qbar_ij^(k) * t_k` — membrane
  only (no B/D bending matrices; this is a membrane-only analysis,
  matching the metallic thin-wall assumption).
- **Failure criteria:**
  - *Maximum Stress* — independent stress ratios, no interaction term.
  - *Tsai-Hill* — `(s1/X)^2 - (s1*s2)/X^2 + (s2/Y)^2 + (t12/S)^2`.
  - *Tsai-Wu* — full quadratic tensor-polynomial form; the interaction
    coefficient `F12 = -0.5*sqrt(F11*F22)` is a **documented, overridable
    assumption**, not an experimentally validated value.
- **Design space:** angles restricted to {0°, +45°, −45°, 90°},
  laminates constrained symmetric and balanced (±45°), searched over a
  bounded, even ply-count range chosen empirically for each region (see
  below) and enumerated deterministically by composition (verified
  order-independent for this pure-membrane problem).
- **Selection:** minimum-mass laminate that is feasible under **all
  three** criteria simultaneously (`FI_MS < 1` AND `FI_TH < 1` AND
  `FI_TW < 1`), with a documented deterministic tie-break.
- One illustrative carbon/epoxy UD material is used throughout
  (`composite/material_database.py`) — not a sourced/traceable dataset.

## Verification strategy

Every mechanics module is checked against hand-computable analytical
cases before being used in a search or comparison — the emphasis
throughout is on catching implementation errors, not on tuning the
final answer. Evidence includes:

- **Analytical cylindrical and spherical membrane relations** — hand
  calculations for hoop/longitudinal/spherical stress, and the
  `sigma_h = 2*sigma_l` invariant.
- **Thickness inversion round-trips** — compute stress from a known
  thickness, invert, and recover that thickness, independently for
  hoop, longitudinal, and spherical directions.
- **Thin-shell vs. exact shell-volume checks** — thin-wall mass
  approximations verified against exact annular-cylinder and spherical-
  shell volumes, confirming close agreement in the thin-wall regime and
  divergence outside it.
- **Pressure/radius/allowable scaling laws** — linear scaling verified
  numerically for thickness and mass in both metallic and composite
  models.
- **`Q`/`Qbar` special cases** — symmetry, `Qbar(0°) = Q`, the 0°/90°
  stiffness-role swap, and the sign flip of the ±45° shear-coupling term.
- **Membrane-resultant back-substitution** — `A @ eps0` recovers the
  prescribed `[Nx, Ny, Nxy]` (barrel) or `[Nm, Nc, 0]` (dome) resultants
  within numerical tolerance, for every representative laminate.
- **Ply-stress recovery consistency** — material-axis stress computed
  via strain-transform-then-`Q` is checked against an independent
  path (`Qbar`-then-stress-transform).
- **Failure-criterion boundary tests** — Maximum Stress, Tsai-Hill, and
  Tsai-Wu each verified to return exactly `FI = 1` at every strength
  boundary (`+Xt`, `-Xc`, `+Yt`, `-Yc`, `±S`).
- **Deterministic candidate enumeration** — repeated generation returns
  identical design spaces; no duplicate compositions; ply-order
  permutation equivalence explicitly verified (not assumed) for both
  the barrel and dome load cases.
- **Independent optimum recomputation** — every selected "winner" (barrel
  and dome) is rebuilt and re-evaluated completely outside the search
  helper, and its thickness, strain, all three FIs, and mass are
  confirmed to match.
- **Metallic/composite subsystem regression** — the full-shell
  comparison recomputes the metallic and composite results from
  scratch and checks them against the documented values from earlier
  in the analysis.
- **Full-shell mass decomposition** — `total = barrel + domes` and
  mass fractions summing to 1, checked for every concept.

**324 automated tests pass** (`pytest`, rerun immediately before
publication — see [Reproduction](#reproduction)).

## Barrel sizing results

| Concept | Thickness | Barrel mass |
|---|---|---|
| Al 2219-T87 | 3.571 mm | 47.797 kg |
| Ti-6Al-4V | 1.579 mm | 32.962 kg |
| Composite `[45₆/−45₆/90₄]s`, 32 plies | 4.000 mm (laminate) | 30.159 kg |

<p align="center">
  <img src="figures/figure_2_thickness_comparison.png" alt="Barrel and dome thickness comparison across Al, Ti, and composite" width="640">
</p>

The composite barrel is the lightest of the three by a clear margin.
Composite "thickness" is the total laminate build-up across 32 plies,
not a single isotropic wall thickness — the two are not constitutively
equivalent, even though both are reported in millimeters here for
comparison.

The selected composite barrel was found by a bounded search (933
candidates, symmetric/balanced, 8–40 plies) requiring feasibility under
all three failure criteria simultaneously (135 of 933 candidates
passed). The Maximum-Stress-only optimum (28 plies, 26.39 kg) is
**not** feasible once interaction effects are considered — it fails
both Tsai-Hill (FI = 1.320) and Tsai-Wu (FI = 1.124) — which is why the
multi-criterion search adds 4 plies (+3.77 kg, ≈14%) over the
Maximum-Stress-only answer.

<p align="center">
  <img src="figures/figure_3_composite_failure_margins.png" alt="Composite governing failure indices for the selected barrel and dome laminates, with FI=1 boundary" width="640">
</p>

## Dome sizing results

| Concept | Thickness | Dome mass (×2) |
|---|---|---|
| Al 2219-T87 | 1.786 mm | 15.932 kg |
| Ti-6Al-4V | 0.789 mm | 10.987 kg |
| Composite `[0₅/90₆]s`, 22 plies | 2.750 mm (laminate) | 13.823 kg |

The dome carries an **equal-biaxial** membrane load
(`N1 = N2 = p*r/2`), fundamentally different from the barrel's
hoop-dominated 2:1 load state. This removes the directional advantage
that let the composite barrel exploit hoop-aligned fiber content: a
detailed numerical investigation (see `tests/test_composite_dome_orientation_sensitivity.py`)
shows that, under equal-biaxial loading, broad orientation families
(0°/90°-balanced, all-±45°, and quasi-isotropic mixes of equal
thickness) are **mechanically identical** — a consequence of the
standard CLT invariant decomposition, where the `cos(4*theta)` term
in `Qbar11 + Qbar12` cancels exactly. The selected dome instead exploits
a small, deliberate 0°/90° *imbalance* (10 plies at 0°, 12 at 90°, no
±45° content) to edge out the symmetric baseline — not a naive
"obvious" answer.

Composite dome mass beats the aluminum domes (13.82 kg vs. 15.93 kg)
but **not** the titanium domes (13.82 kg vs. 10.99 kg) — the reverse of
the barrel ranking, and the reason the full-shell comparison below
comes out so close between titanium and composite.

## Full pressure-shell trade

All three concepts are evaluated against the identical tank geometry
and pressure requirement (see [above](#tank-geometry-and-pressure-case)); metallic
concepts use the ultimate-at-burst convention, and the composite uses
the multi-criterion CLT sizing search — **the same external
requirement, evaluated through two different constitutive/failure
models; not an identical certification basis.**

| Concept | Barrel (kg) | Dome (kg) | **Total (kg)** | f_barrel | f_dome | kg/m³ | Δ vs. lightest |
|---|---|---|---|---|---|---|---|
| Al 2219-T87 | 47.797 | 15.932 | **63.730** | 0.750 | 0.250 | 37.45 | +19.780 (+45.0%) |
| Ti-6Al-4V | 32.962 | 10.987 | **43.949** | 0.750 | 0.250 | 25.83 | +0.000 |
| Composite | 30.159 | 13.823 | **43.982** | 0.686 | 0.314 | 25.85 | +0.033 (+0.08%) |

Both metals reproduce the same fixed **75%/25%** barrel/dome mass
split — a consequence of `t_dome = 0.5 * t_barrel,hoop` combined with
this tank's length-to-radius ratio, independent of material. **The
composite does not reproduce this split** (69%/31%) because its
barrel and dome are independently sized, each against its own load
state and its own optimal fiber layup, rather than inheriting one
fixed thickness ratio from a shared isotropic constitutive law.

**Final ranking (from actual computed masses, not inferred from the
barrel-only result): titanium is lightest, with the composite
0.033 kg (0.08%) heavier — a difference this idealized model cannot
meaningfully resolve.** Aluminum is 45% heavier than either.

## Composite dome robustness observation

The selected composite dome sits very close to its Tsai-Hill failure
boundary (**FI = 0.998**) — the near-active criterion. **Tsai-Hill does
not depend on the Tsai-Wu `F12` interaction-coefficient assumption at
all** (`F12` appears only in the Tsai-Wu formula) — these are two
separate modeling uncertainties and should not be conflated. The
dome's design should be read as *marginal with respect to the assumed
material strengths, load, and model inputs generally* — a change in
material strength, pressure, or geometry could plausibly flip
feasibility; changing `F12` would only move the (currently
non-critical) Tsai-Wu margin.

<p align="center">
  <img src="figures/figure_4_dome_robustness_trade.png" alt="Composite dome robustness trade: selected 22-ply dome vs next-heavier 24-ply feasible dome" width="640">
</p>

As a **robustness observation, not a redesign**, the next-heavier
multi-criterion-feasible candidate in the same search is an all-±45°
laminate (`[45₆/−45₆]s`, 24 plies) at 15.080 kg — a **+1.257 kg**
penalty over the selected design — but with the worst governing FI
dropping from 0.998 to 0.833, a substantially larger margin. The
selected (lighter, more marginal) design remains the reported optimum;
this is shown to illustrate the cost of trading margin for mass, not to
recommend the heavier candidate.

## Limitations

This is an **idealized pressure-shell structural trade**, not a
complete propellant-tank dry-mass prediction. The following are
explicitly **not modeled**, and may affect the three material concepts
very differently:

- liner and liner/laminate load sharing (relevant for a real composite
  overwrapped pressure vessel),
- bosses, polar openings, and openings generally,
- metallic-to-composite or metallic-to-metallic joints,
- local reinforcements and doublers,
- dome-to-cylinder transition structure,
- filament-winding path constraints (geodesic vs. non-geodesic paths,
  continuously varying fiber angle over the dome — this model uses one
  fixed angle per ply, uniform over the whole dome patch),
- polar thickness buildup and winding overlap,
- manufacturing knockdowns (defects, voids, process variability),
- buckling,
- fatigue and cyclic life,
- cryogenic environmental effects,
- insulation, supports, and plumbing mass.

Because these omissions do not affect aluminum, titanium, and a
composite laminate equally (a liner and boss reinforcement, for
example, would likely load the composite concept disproportionately),
**the near-tie between titanium and the composite reported above
should be treated as fragile, not decisive** — it is well within the
margin these omitted effects could shift.

## Repository structure

```
src/tankwall/
    geometry.py, materials.py, material_database.py, pressures.py
    membrane.py, sizing.py, applicability.py, mass.py    # metallic thin-wall mechanics
    trade_study.py                                        # metallic barrel/dome/full-shell sizing
    full_shell_comparison.py                              # common Al/Ti/composite comparison
    composite/
        lamina.py, material_database.py                   # composite ply properties
        resultants.py, dome_resultants.py                  # barrel and dome membrane resultants
        stiffness.py, laminate.py, ply_stress.py            # CLT core (Q, Qbar, A, strain, ply stress)
        failure.py                                          # Maximum Stress, Tsai-Hill, Tsai-Wu
        mass.py                                             # composite barrel/dome mass
        barrel_sizing.py, dome_sizing.py                    # bounded multi-criterion sizing searches
        dome_analysis.py                                    # local dome laminate membrane analysis
tests/          # 324 verification tests (analytical, regression, and consistency checks)
examples/       # runnable scripts reproducing every result and figure in this README
reports/        # generated Markdown sizing reports
figures/        # generated PNGs embedded above
```

## Reproduction

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,plots]"
pytest
```

Reproduce the individual results (all deterministic):

```bash
python examples/sanity_case.py                          # Session 1: metallic barrel mechanics sanity check
python examples/metallic_material_trade.py               # Al-vs-Ti barrel-only trade
python examples/full_shell_material_trade.py              # Al-vs-Ti complete pressure-shell (barrel+dome)
python examples/composite_barrel_sanity_case.py            # composite barrel CLT sanity case
python examples/composite_barrel_sizing.py                  # composite barrel sizing search (Maximum Stress)
python examples/composite_barrel_failure_sensitivity.py      # composite barrel multi-criterion search
python examples/composite_dome_sanity_case.py                 # composite dome CLT sanity case
python examples/composite_dome_sizing.py                       # composite dome multi-criterion search
python examples/full_pressure_shell_material_trade.py           # the final Al/Ti/composite comparison
python examples/generate_portfolio_figures.py                     # regenerate figures/*.png
```

## License

MIT — see [LICENSE](LICENSE).
