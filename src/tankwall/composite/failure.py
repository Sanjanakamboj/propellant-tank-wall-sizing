"""Maximum Stress first-ply failure criterion.

For each ply, the material-axis stress (sigma1, sigma2, tau12) is
normalized by the sign-appropriate strength allowable (all allowables
are stored as positive magnitudes on `CompositeLamina`):

    r1  = sigma1 / Xt   if sigma1 >= 0   else  abs(sigma1) / Xc
    r2  = sigma2 / Yt   if sigma2 >= 0   else  abs(sigma2) / Yc
    r12 = abs(tau12) / S

    FI_max = max(r1, r2, r12)

Failure is predicted when FI_max >= 1. This session implements ONLY
Maximum Stress — no Tsai-Wu / Tsai-Hill interaction criteria — to keep
the composite mechanics foundation transparent and easy to verify
before adding more sophisticated (and more opaque) failure theories.
"""

from dataclasses import dataclass

from .lamina import CompositeLamina
from .laminate import Laminate
from .ply_stress import PlyStressResult

_MODE_LABELS = {
    "r1": {True: "fiber-tension", False: "fiber-compression"},
    "r2": {True: "transverse-tension", False: "transverse-compression"},
    "r12": {True: "shear", False: "shear"},
}


@dataclass(frozen=True)
class FailureResult:
    """Maximum Stress failure assessment for a single ply.

    Attributes:
        ply_index: Index of the ply this result belongs to.
        angle_deg: That ply's orientation, degrees.
        r1: Fiber-direction (1) normalized demand.
        r2: Transverse-direction (2) normalized demand.
        r12: Shear normalized demand.
        failure_index: max(r1, r2, r12).
        governing_mode: Which ratio governs — one of "fiber-tension",
            "fiber-compression", "transverse-tension",
            "transverse-compression", "shear".
    """

    ply_index: int
    angle_deg: float
    r1: float
    r2: float
    r12: float
    failure_index: float
    governing_mode: str


def max_stress_failure_index(
    ply_index: int,
    angle_deg: float,
    material_stress: "tuple[float, float, float]",
    material: CompositeLamina,
) -> FailureResult:
    """Compute the Maximum Stress failure index for one ply's material-
    axis stress state against its own material's strength allowables."""
    sigma1, sigma2, tau12 = material_stress

    r1 = sigma1 / material.Xt if sigma1 >= 0.0 else abs(sigma1) / material.Xc
    r2 = sigma2 / material.Yt if sigma2 >= 0.0 else abs(sigma2) / material.Yc
    r12 = abs(tau12) / material.S

    ratios = {"r1": r1, "r2": r2, "r12": r12}
    governing_key = max(ratios, key=ratios.get)
    failure_index = ratios[governing_key]

    if governing_key == "r1":
        governing_mode = _MODE_LABELS["r1"][sigma1 >= 0.0]
    elif governing_key == "r2":
        governing_mode = _MODE_LABELS["r2"][sigma2 >= 0.0]
    else:
        governing_mode = "shear"

    return FailureResult(
        ply_index=ply_index,
        angle_deg=angle_deg,
        r1=r1,
        r2=r2,
        r12=r12,
        failure_index=failure_index,
        governing_mode=governing_mode,
    )


def max_stress_laminate_failure(
    laminate: Laminate, ply_stress_results: "list[PlyStressResult]"
) -> FailureResult:
    """Compute the Maximum Stress failure index for every ply in the
    laminate and return the GOVERNING (maximum failure_index) result —
    i.e. the first-ply-failure prediction for the whole laminate.
    """
    if len(ply_stress_results) != laminate.ply_count:
        raise ValueError(
            f"ply_stress_results length ({len(ply_stress_results)}) must match "
            f"laminate ply_count ({laminate.ply_count})"
        )

    per_ply = [
        max_stress_failure_index(
            ply_index=result.ply_index,
            angle_deg=result.angle_deg,
            material_stress=result.material_stress,
            material=laminate.plies[result.ply_index].material,
        )
        for result in ply_stress_results
    ]

    return max(per_ply, key=lambda r: r.failure_index)
