"""Ply failure criteria: Maximum Stress, Tsai-Hill, Tsai-Wu.

## Maximum Stress (Session 4)

For each ply, the material-axis stress (sigma1, sigma2, tau12) is
normalized by the sign-appropriate strength allowable (all allowables
are stored as positive magnitudes on `CompositeLamina`):

    r1  = sigma1 / Xt   if sigma1 >= 0   else  abs(sigma1) / Xc
    r2  = sigma2 / Yt   if sigma2 >= 0   else  abs(sigma2) / Yc
    r12 = abs(tau12) / S

    FI_max = max(r1, r2, r12)

Failure is predicted when FI_max >= 1. Maximum Stress has no stress
interaction terms and identifies a specific governing mode (fiber vs.
transverse vs. shear, tension vs. compression).

## Tsai-Hill (Session 6)

An interaction (quadratic, Hill-type) criterion. Uses the
sign-appropriate strength for each term, exactly as Maximum Stress
does, but couples sigma1 and sigma2 through a cross term:

    X = Xt if sigma1 >= 0 else Xc     (positive magnitude)
    Y = Yt if sigma2 >= 0 else Yc     (positive magnitude)

    FI_TH = (sigma1/X)^2 - (sigma1*sigma2)/X^2 + (sigma2/Y)^2 + (tau12/S)^2

This is the common engineering (Azzi-Tsai-Hill-style) form used e.g. in
Kaw, "Mechanics of Composite Materials" — the cross term denominator
uses X^2 only (not a combination of X and Y), which is the standard
simplification of Hill's anisotropic yield criterion for ply-level use.
FI_TH < 1 -> pass, FI_TH >= 1 -> fail. Tsai-Hill is a SCALAR interaction
index: unlike Maximum Stress, it does NOT identify a distinct physical
failure mode (fiber vs. matrix vs. shear) — reporting one would be
misleading, so `TsaiHillResult` carries no governing-mode field.

## Tsai-Wu (Session 6)

A fully quadratic tensor-polynomial interaction criterion:

    F1  = 1/Xt - 1/Xc
    F2  = 1/Yt - 1/Yc
    F11 = 1 / (Xt*Xc)
    F22 = 1 / (Yt*Yc)
    F66 = 1 / S^2
    F12 = -0.5 * sqrt(F11*F22)          (DEFAULT — see below)

    FI_TW = F1*sigma1 + F2*sigma2 + F11*sigma1^2 + F22*sigma2^2
            + F66*tau12^2 + 2*F12*sigma1*sigma2

FI_TW < 1 -> pass, FI_TW >= 1 -> fail. Like Tsai-Hill, this is a scalar
interaction index with no distinct physical failure mode.

**F12 assumption:** the interaction coefficient F12 cannot be
determined from Xt/Xc/Yt/Yc/S alone — it requires a biaxial
(off-axis or combined-load) test that this project does not have data
for. The commonly used default `F12 = -0.5*sqrt(F11*F22)` (sometimes
called Tsai's estimate, other conventions exist, e.g. Yeh-Stratton or
Yamada) is used here as a documented, OVERRIDABLE ASSUMPTION — it is
NOT experimentally validated for the illustrative material in this
project. Pass an explicit `F12` to any Tsai-Wu function to override it.
"""

import math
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


# --- Tsai-Hill (Session 6) --------------------------------------------------


@dataclass(frozen=True)
class TsaiHillResult:
    """Tsai-Hill failure assessment for a single ply.

    Attributes:
        ply_index: Index of the ply this result belongs to.
        angle_deg: That ply's orientation, degrees.
        material_stress: (sigma1, sigma2, tau12) used, Pa.
        failure_index: The Tsai-Hill quadratic interaction index. No
            distinct physical failure mode is identified (see module
            docstring) — Tsai-Hill is a scalar interaction criterion.
    """

    ply_index: int
    angle_deg: float
    material_stress: "tuple[float, float, float]"
    failure_index: float


def tsai_hill_failure_index(
    ply_index: int,
    angle_deg: float,
    material_stress: "tuple[float, float, float]",
    material: CompositeLamina,
) -> TsaiHillResult:
    """Compute the Tsai-Hill failure index for one ply (see module
    docstring for the exact equation and sign convention)."""
    sigma1, sigma2, tau12 = material_stress

    X = material.Xt if sigma1 >= 0.0 else material.Xc
    Y = material.Yt if sigma2 >= 0.0 else material.Yc

    failure_index = (
        (sigma1 / X) ** 2
        - (sigma1 * sigma2) / (X ** 2)
        + (sigma2 / Y) ** 2
        + (tau12 / material.S) ** 2
    )

    return TsaiHillResult(
        ply_index=ply_index,
        angle_deg=angle_deg,
        material_stress=material_stress,
        failure_index=failure_index,
    )


def tsai_hill_laminate_failure(
    laminate: Laminate, ply_stress_results: "list[PlyStressResult]"
) -> TsaiHillResult:
    """Tsai-Hill index for every ply in the laminate; returns the
    GOVERNING (maximum failure_index) result."""
    if len(ply_stress_results) != laminate.ply_count:
        raise ValueError(
            f"ply_stress_results length ({len(ply_stress_results)}) must match "
            f"laminate ply_count ({laminate.ply_count})"
        )

    per_ply = [
        tsai_hill_failure_index(
            ply_index=result.ply_index,
            angle_deg=result.angle_deg,
            material_stress=result.material_stress,
            material=laminate.plies[result.ply_index].material,
        )
        for result in ply_stress_results
    ]
    return max(per_ply, key=lambda r: r.failure_index)


# --- Tsai-Wu (Session 6) ----------------------------------------------------


@dataclass(frozen=True)
class TsaiWuCoefficients:
    """Tsai-Wu tensor-polynomial coefficients for one material.

    Attributes:
        F1, F2, F11, F22, F66: Standard Tsai-Wu coefficients derived
            from Xt, Xc, Yt, Yc, S (see module docstring).
        F12: The interaction coefficient actually used.
        F12_is_default: True if F12 was computed from the documented
            default assumption (`-0.5*sqrt(F11*F22)`) rather than an
            explicit caller-supplied override.
    """

    F1: float
    F2: float
    F11: float
    F22: float
    F66: float
    F12: float
    F12_is_default: bool


def tsai_wu_coefficients(material: CompositeLamina, F12: "float | None" = None) -> TsaiWuCoefficients:
    """Compute the Tsai-Wu coefficients for a material.

    F12 defaults to `-0.5*sqrt(F11*F22)` (a documented, UNVALIDATED
    assumption — see module docstring) unless an explicit value is
    supplied, in which case that value is used verbatim and
    `F12_is_default` is False.
    """
    F1 = 1.0 / material.Xt - 1.0 / material.Xc
    F2 = 1.0 / material.Yt - 1.0 / material.Yc
    F11 = 1.0 / (material.Xt * material.Xc)
    F22 = 1.0 / (material.Yt * material.Yc)
    F66 = 1.0 / (material.S ** 2)

    if F12 is None:
        F12_value = -0.5 * math.sqrt(F11 * F22)
        is_default = True
    else:
        if not math.isfinite(F12):
            raise ValueError(f"F12 must be finite, got {F12!r}")
        F12_value = F12
        is_default = False

    return TsaiWuCoefficients(F1=F1, F2=F2, F11=F11, F22=F22, F66=F66, F12=F12_value, F12_is_default=is_default)


@dataclass(frozen=True)
class TsaiWuResult:
    """Tsai-Wu failure assessment for a single ply.

    Attributes:
        ply_index: Index of the ply this result belongs to.
        angle_deg: That ply's orientation, degrees.
        material_stress: (sigma1, sigma2, tau12) used, Pa.
        failure_index: The Tsai-Wu quadratic interaction index. No
            distinct physical failure mode is identified (see module
            docstring) — Tsai-Wu is a scalar interaction criterion.
        coefficients: The TsaiWuCoefficients used for this evaluation.
    """

    ply_index: int
    angle_deg: float
    material_stress: "tuple[float, float, float]"
    failure_index: float
    coefficients: TsaiWuCoefficients


def tsai_wu_failure_index(
    ply_index: int,
    angle_deg: float,
    material_stress: "tuple[float, float, float]",
    material: CompositeLamina,
    F12: "float | None" = None,
) -> TsaiWuResult:
    """Compute the Tsai-Wu failure index for one ply (see module
    docstring for the exact equation and the F12 assumption)."""
    sigma1, sigma2, tau12 = material_stress
    coeffs = tsai_wu_coefficients(material, F12)

    failure_index = (
        coeffs.F1 * sigma1
        + coeffs.F2 * sigma2
        + coeffs.F11 * sigma1 ** 2
        + coeffs.F22 * sigma2 ** 2
        + coeffs.F66 * tau12 ** 2
        + 2.0 * coeffs.F12 * sigma1 * sigma2
    )

    return TsaiWuResult(
        ply_index=ply_index,
        angle_deg=angle_deg,
        material_stress=material_stress,
        failure_index=failure_index,
        coefficients=coeffs,
    )


def tsai_wu_laminate_failure(
    laminate: Laminate,
    ply_stress_results: "list[PlyStressResult]",
    F12: "float | None" = None,
) -> TsaiWuResult:
    """Tsai-Wu index for every ply in the laminate; returns the
    GOVERNING (maximum failure_index) result."""
    if len(ply_stress_results) != laminate.ply_count:
        raise ValueError(
            f"ply_stress_results length ({len(ply_stress_results)}) must match "
            f"laminate ply_count ({laminate.ply_count})"
        )

    per_ply = [
        tsai_wu_failure_index(
            ply_index=result.ply_index,
            angle_deg=result.angle_deg,
            material_stress=result.material_stress,
            material=laminate.plies[result.ply_index].material,
            F12=F12,
        )
        for result in ply_stress_results
    ]
    return max(per_ply, key=lambda r: r.failure_index)


# --- Combined multi-criterion evaluation (Session 6) ------------------------


@dataclass(frozen=True)
class MultiCriterionFailureResult:
    """Bundles the governing Maximum Stress, Tsai-Hill, and Tsai-Wu
    results for one laminate, all evaluated from the SAME ply stress
    states.

    Two distinct feasibility concepts are exposed, matching the
    Session 5 vs. Session 6 semantics:
        - `is_max_stress_feasible`: the Session 5 definition
          (backward-compatible), FI_MS < 1.
        - `is_multi_criterion_feasible`: FI_MS < 1 AND FI_TH < 1 AND
          FI_TW < 1 — the new, stricter Session 6 definition.
    """

    max_stress: FailureResult
    tsai_hill: TsaiHillResult
    tsai_wu: TsaiWuResult

    @property
    def is_max_stress_feasible(self) -> bool:
        return self.max_stress.failure_index < 1.0

    @property
    def is_tsai_hill_feasible(self) -> bool:
        return self.tsai_hill.failure_index < 1.0

    @property
    def is_tsai_wu_feasible(self) -> bool:
        return self.tsai_wu.failure_index < 1.0

    @property
    def is_multi_criterion_feasible(self) -> bool:
        return self.is_max_stress_feasible and self.is_tsai_hill_feasible and self.is_tsai_wu_feasible


def evaluate_all_criteria_laminate(
    laminate: Laminate,
    ply_stress_results: "list[PlyStressResult]",
    F12: "float | None" = None,
) -> MultiCriterionFailureResult:
    """Evaluate Maximum Stress, Tsai-Hill, and Tsai-Wu for the same
    laminate/ply-stress state and bundle the three governing results."""
    return MultiCriterionFailureResult(
        max_stress=max_stress_laminate_failure(laminate, ply_stress_results),
        tsai_hill=tsai_hill_laminate_failure(laminate, ply_stress_results),
        tsai_wu=tsai_wu_laminate_failure(laminate, ply_stress_results, F12),
    )
