# Composite Dome Sizing Report

- Radius: 0.5 m, burst pressure: 3.00 MPa (Nm = Nc = 750,000 N/m)
- Material: Carbon/epoxy UD (illustrative)
- Design space: angles (0, +45, -45, 90), symmetric, balanced +-45, total plies in [8, 24]
- An initial narrower range of [8, 20] plies was tried first and found ZERO multi-criterion-feasible candidates; the range was deliberately revised to [8, 24], confirmed to contain the same minimum-mass winner as much wider ranges (checked up to 40 plies).
- Candidates evaluated: 239
- Maximum-Stress-only feasible: 27
- Multi-criterion feasible (MS AND TH AND TW): 15

## Selected idealized composite dome laminate

- Stacking sequence: `[0/0/0/0/0/90/90/90/90/90/90]s`
- Ply count: 22
- Laminate thickness: 2.7500 mm
- Idealized composite dome mass (both domes): 13.8230 kg
- Maximum Stress FI: 0.9552 (ply 5, 90 deg, transverse-tension)
- Tsai-Hill FI: 0.9981
- Tsai-Wu FI: 0.8216

## Dome-only comparison vs Session 3 metallic results (idealized)

| Candidate | dome thickness (mm) | dome mass (kg) |
|---|---|---|
| Composite (Session 8) | 2.7500 | 13.8230 |
| Al 2219-T87 (Session 3) | 1.7857 | 15.9324 |
| Ti-6Al-4V (Session 3) | 0.7895 | 10.9873 |

**NOTE:** this is a dome-only idealized comparison. Barrel and dome masses are not summed here — no full-pressure-shell material conclusion is valid from this result.
