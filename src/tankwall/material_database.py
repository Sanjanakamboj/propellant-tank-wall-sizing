"""Canonical metallic material dataset for the Session 2 material trade.

All candidate material properties live HERE, in one place, so scripts,
tests, and README examples reference the same objects instead of
duplicating hard-coded numbers.

LABELING: the property values below are ILLUSTRATIVE / REPRESENTATIVE
figures for a preliminary, portfolio-level trade study. They are of the
right order of magnitude for the named alloys but are NOT sourced,
certified design allowables (e.g. not MMPDS/AGATE-traceable A- or
B-basis values). Do not use them for real flight hardware sizing.

Candidates:
    - Al 2219-T87: a common cryogenic-tank aluminum alloy (e.g. Space
      Shuttle External Tank).
    - Ti-6Al-4V (annealed): a common aerospace titanium alloy used for
      pressure vessels and COPV liners.
"""

from .materials import MetallicMaterial

AL_2219_T87 = MetallicMaterial(
    name="Al 2219-T87 (illustrative)",
    density=2840.0,          # kg/m^3
    yield_strength=350e6,    # Pa (~50.8 ksi, representative)
    ultimate_strength=420e6,  # Pa (~60.9 ksi, representative)
    youngs_modulus=73.1e9,   # Pa
    poisson_ratio=0.33,
)

TI_6AL_4V = MetallicMaterial(
    name="Ti-6Al-4V annealed (illustrative)",
    density=4430.0,          # kg/m^3
    yield_strength=880e6,    # Pa (~128 ksi, representative)
    ultimate_strength=950e6,  # Pa (~138 ksi, representative)
    youngs_modulus=113.8e9,  # Pa
    poisson_ratio=0.34,
)

# The candidate set used by the Session 2 metallic trade study.
METALLIC_CANDIDATES = (AL_2219_T87, TI_6AL_4V)
