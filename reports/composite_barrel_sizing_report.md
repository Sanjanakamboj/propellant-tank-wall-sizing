# Composite Barrel Sizing Report

- Radius: 0.5 m, barrel length: 1.5 m, burst pressure: 3.00 MPa
- Material: Carbon/epoxy UD (illustrative)
- Design space: angles (0, +45, -45, 90), symmetric, balanced +-45, total plies in [8, 40]
- Candidates evaluated: 933

## Session 5 (historical reference) — Maximum Stress only

- Maximum-Stress-feasible candidates: 152
- Selected stacking sequence: `[45/45/45/45/45/45/-45/-45/-45/-45/-45/-45/90/90]s`
- Ply count: 28, thickness: 3.5000 mm, mass: 26.3894 kg
- Maximum Stress FI: 0.9510 (ply 0, 45 deg, transverse-tension)
- Re-evaluated: Tsai-Hill FI = 1.3200, Tsai-Wu FI = 1.1239
- Multi-criterion feasible: **False**

## Session 6 — Multi-criterion (Maximum Stress AND Tsai-Hill AND Tsai-Wu)

- Multi-criterion-feasible candidates: 135
- Selected stacking sequence: `[45/45/45/45/45/45/-45/-45/-45/-45/-45/-45/90/90/90/90]s`
- Ply count: 32, thickness: 4.0000 mm, mass: 30.1593 kg
- Maximum Stress FI: 0.8512
- Tsai-Hill FI: 0.8642
- Tsai-Wu FI: 0.7659

## Session 5 vs Session 6 winner comparison

| Winner | plies | thickness (mm) | mass (kg) | FI_MS | FI_TH | FI_TW |
|---|---|---|---|---|---|---|
| Session 5 (MS-only) | 28 | 3.5000 | 26.3894 | 0.9510 | 1.3200 | 1.1239 |
| Session 6 (multi-criterion) | 32 | 4.0000 | 30.1593 | 0.8512 | 0.8642 | 0.7659 |

Mass penalty of requiring all three criteria: **3.7699 kg** (4 added plies).

## Barrel-only comparison vs Session 2 metallic results (Session 6 composite)

| Candidate | thickness (mm) | mass (kg) |
|---|---|---|
| Composite (Session 6, multi-criterion) | 4.0000 | 30.1593 |
| Al 2219-T87 (Session 2) | 3.5714 | 47.7971 |
| Ti-6Al-4V (Session 2) | 1.5789 | 32.9619 |

**NOTE:** this remains a barrel-only comparison. Composite dome mass is not modeled yet, so no full-tank mass conclusion is valid from this result.
