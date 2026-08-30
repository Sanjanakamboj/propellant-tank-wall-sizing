"""Canonical composite lamina dataset for Session 4.

As with `tankwall.material_database` for metallics, all composite
lamina properties used in this session's tests and sanity case live
HERE, in one place — no duplicated hard-coded numbers elsewhere.

LABELING: these are ILLUSTRATIVE / REPRESENTATIVE round-number
properties for a generic unidirectional carbon-fiber/epoxy prepreg
ply, of the right order of magnitude for that material class. They are
NOT a sourced, traceable dataset (e.g. not from a material
qualification report) and must not be used for real design work.
"""

from .lamina import CompositeLamina

CARBON_EPOXY_UD = CompositeLamina(
    name="Carbon/epoxy UD (illustrative)",
    E1=140e9,          # Pa, fiber-direction modulus
    E2=10e9,           # Pa, transverse modulus
    G12=5e9,           # Pa, in-plane shear modulus
    nu12=0.30,         # major Poisson's ratio
    density=1600.0,    # kg/m^3
    ply_thickness=0.000125,  # m (0.125 mm, a typical cured ply thickness)
    Xt=1500e6,         # Pa, fiber tensile strength
    Xc=1200e6,         # Pa, fiber compressive strength
    Yt=50e6,           # Pa, transverse tensile strength
    Yc=200e6,          # Pa, transverse compressive strength
    S=70e6,            # Pa, in-plane shear strength
)
