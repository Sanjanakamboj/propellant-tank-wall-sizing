"""Pressure / design requirement representation.

Convention (see README.md "Pressure convention" section):
    All pressures in this module are DIFFERENTIAL internal pressure
    relative to the external environment (i.e. gauge pressure w.r.t.
    whatever ambient the tank sees), in pascals (Pa). This is the
    pressure that loads the tank wall in membrane tension.

This module keeps the physical pressure (MEOP), the applied design
factors, and the resulting design pressures separate and explicit —
factors are never buried inside the stress/thickness equations.
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class PressureRequirement:
    """Pressure requirement for a tank design.

    Attributes:
        meop: Maximum Expected Operating Pressure, Pa (differential).
        proof_factor: Proof pressure factor applied to MEOP (dimensionless,
            >= 1). Optional in the sense that a value of 1.0 means "proof
            pressure equals MEOP"; the field itself is always required so
            the assumption is visible rather than implicit.
        burst_factor: Burst pressure factor applied to MEOP (dimensionless,
            > 1 for any real margin).
    """

    meop: float
    proof_factor: float
    burst_factor: float

    def __post_init__(self) -> None:
        _require_positive_finite(self.meop, "meop")
        _require_positive_finite(self.proof_factor, "proof_factor")
        _require_positive_finite(self.burst_factor, "burst_factor")
        if self.proof_factor < 1.0:
            raise ValueError(
                f"proof_factor must be >= 1.0, got {self.proof_factor!r}"
            )
        if self.burst_factor < 1.0:
            raise ValueError(
                f"burst_factor must be >= 1.0, got {self.burst_factor!r}"
            )

    @property
    def proof_pressure(self) -> float:
        """Proof pressure = proof_factor * MEOP, Pa (differential)."""
        return self.proof_factor * self.meop

    @property
    def burst_pressure(self) -> float:
        """Burst (design) pressure = burst_factor * MEOP, Pa (differential)."""
        return self.burst_factor * self.meop


def _require_positive_finite(value: float, name: str) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite, got {value!r}")
    if value <= 0.0:
        raise ValueError(f"{name} must be positive, got {value!r}")
