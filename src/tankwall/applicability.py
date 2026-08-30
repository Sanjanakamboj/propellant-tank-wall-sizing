"""Thin-wall applicability check.

Thin-wall membrane theory (sigma = p*r/t and p*r/(2t)) is an
approximation that neglects through-thickness stress gradients and
radial stress. It is conventionally considered acceptable when the
radius-to-thickness ratio is large:

    r / t >= 10   (equivalently t / r <= 0.1)

This threshold (r/t >= 10, i.e. t/r <= ~0.1) is a widely used
engineering rule of thumb for pressure-vessel preliminary design. It
is an APPROXIMATION GUIDELINE, not a certification or code boundary
(e.g. it is not a substitute for ASME BPVC or similar thick-wall
design rules). A tank whose sized wall fails this check should be
flagged for a thick-wall (e.g. Lame) treatment rather than silently
accepted.
"""

from dataclasses import dataclass
import math

THIN_WALL_R_OVER_T_THRESHOLD = 10.0


@dataclass(frozen=True)
class ThinWallCheck:
    """Result of a thin-wall applicability check.

    Attributes:
        radius: Radius used for the check, m.
        thickness: Thickness used for the check, m.
        r_over_t: radius / thickness ratio, dimensionless.
        threshold: The r/t threshold applied (see module docstring).
        is_thin_wall: True if r_over_t >= threshold.
    """

    radius: float
    thickness: float
    r_over_t: float
    threshold: float
    is_thin_wall: bool

    def warning(self) -> str | None:
        """A human-readable warning if the thin-wall approximation is
        not applicable; None if the geometry passes the check."""
        if self.is_thin_wall:
            return None
        return (
            f"Thin-wall approximation may NOT be appropriate: "
            f"r/t = {self.r_over_t:.2f} < threshold {self.threshold:.2f}. "
            "Consider thick-wall (Lame) analysis instead of membrane theory."
        )


def check_thin_wall(
    radius: float,
    thickness: float,
    threshold: float = THIN_WALL_R_OVER_T_THRESHOLD,
) -> ThinWallCheck:
    """Evaluate whether the thin-wall membrane approximation is
    appropriate for the given radius and thickness.

    Raises ValueError on non-positive/non-finite inputs. Does NOT raise
    on a thin-wall violation — callers should inspect
    ThinWallCheck.is_thin_wall / .warning() and decide how to proceed
    (this session returns a diagnostic rather than silently failing or
    silently succeeding).
    """
    for value, name in ((radius, "radius"), (thickness, "thickness"), (threshold, "threshold")):
        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite, got {value!r}")
        if value <= 0.0:
            raise ValueError(f"{name} must be positive, got {value!r}")

    r_over_t = radius / thickness
    return ThinWallCheck(
        radius=radius,
        thickness=thickness,
        r_over_t=r_over_t,
        threshold=threshold,
        is_thin_wall=r_over_t >= threshold,
    )
