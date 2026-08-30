# Session 5 — Composite Barrel Sizing Report
- Radius: 0.5 m, barrel length: 1.5 m, burst pressure: 3.00 MPa
- Material: Carbon/epoxy UD (illustrative)
- Design space: angles (0, +45, -45, 90), symmetric, balanced +-45, total plies in [8, 40]
- Candidates evaluated: 933
- Feasible candidates (FI < 1): 152

## Selected laminate
- Stacking sequence: `[45/45/45/45/45/45/-45/-45/-45/-45/-45/-45/90/90]s`
- Ply count: 28
- Laminate thickness: 3.5000 mm
- Barrel mass: 26.3894 kg
- Governing ply: index 0 (45 deg), mode: transverse-tension
- Governing FI: 0.9510

## Barrel-only comparison vs Session 2 metallic results
| Candidate | thickness (mm) | mass (kg) |
|---|---|---|
| Composite (this session) | 3.5000 | 26.3894 |
| Al 2219-T87 (Session 2) | 3.5714 | 47.7971 |
| Ti-6Al-4V (Session 2) | 1.5789 | 32.9619 |

**NOTE:** this is a barrel-only comparison. Composite dome mass is not modeled yet, so no full-tank mass conclusion is valid from this result.
