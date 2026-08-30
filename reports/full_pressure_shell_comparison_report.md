# Full Idealized Pressure-Shell Material Trade

- Radius: 0.5 m, barrel length: 1.5 m
- MEOP: 2.00 MPa, burst factor: 1.50, burst pressure: 3.00 MPa
- Internal volume (identical for all concepts): 1.7017 m^3
- Metallic concepts: Session 2-3 ultimate-at-burst thin-wall sizing. Composite concept: Session 5-8 multi-criterion (Maximum Stress AND Tsai-Hill AND Tsai-Wu) first-ply CLT sizing. Same external geometry/pressure requirement, NOT an identical certification basis.

## Comparison

| Concept | barrel (kg) | dome (kg) | total (kg) | f_barrel | f_dome | m/V (kg/m3) | Δ vs lightest (kg) |
|---|---|---|---|---|---|---|---|
| Al 2219-T87 | 47.7971 | 15.9324 | 63.7295 | 0.7500 | 0.2500 | 37.451 | 19.7802 |
| Ti-6Al-4V | 32.9619 | 10.9873 | 43.9492 | 0.7500 | 0.2500 | 25.827 | 0.0000 |
| Composite (carbon/epoxy UD) | 30.1593 | 13.8230 | 43.9823 | 0.6857 | 0.3143 | 25.846 | 0.0331 |

**Lightest concept: Ti-6Al-4V** (43.9492 kg).

## Composite selected layups

- Barrel: `[45/45/45/45/45/45/-45/-45/-45/-45/-45/-45/90/90/90/90]s`, 32 plies, 4.0000 mm, 30.1593 kg -- FI_MS=0.8512, FI_TH=0.8642, FI_TW=0.7659
- Domes: `[0/0/0/0/0/90/90/90/90/90/90]s`, 22 plies, 2.7500 mm, 13.8230 kg -- FI_MS=0.9552, FI_TH=0.9981, FI_TW=0.8216

## Composite dome marginality note

Selected dome Tsai-Hill FI = 0.9981 (near-boundary). Tsai-Hill does not depend on the Tsai-Wu F12 assumption -- these are separate modeling uncertainties.
Next-heavier multi-criterion-feasible candidate: `[45/45/45/45/45/45/-45/-45/-45/-45/-45/-45]s`, 15.0796 kg (+1.2566 kg), worst FI = 0.8333. This is a robustness observation only -- the selected optimum is unchanged.

**LIMITATIONS:** idealized pressure-shell comparison only. Excludes metallic/composite joints, bosses/openings, plumbing interfaces, supports, a composite liner (if required), polar buildup, winding overlap, local reinforcement, dome-cylinder transition structure, buckling, fatigue, cryogenic effects, and manufacturing knockdowns. Not a complete propellant-tank dry-mass comparison.
