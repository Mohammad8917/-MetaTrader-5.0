"""Measure candle contact with one horizontal level."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from numbers import Real

from core.contracts import Candle


@dataclass(frozen=True, slots=True)
class Touch:
    index: int
    timestamp: datetime
    level: float
    distance: float


def find_touches(
    candles: Sequence[Candle],
    level: Real,
    tolerance: Real,
    *,
    wick_based: bool = True,
) -> tuple[Touch, ...]:
    """Return candles whose selected price range is within the tolerance.

    Type errors identify unsupported types; value errors identify numeric
    inputs outside the finite, non-negative domain.
    """
    if isinstance(level, bool) or not isinstance(level, Real):
        raise TypeError("level must be a real number")
    if isinstance(tolerance, bool) or not isinstance(tolerance, Real):
        raise TypeError("tolerance must be a real number")
    if not isinstance(wick_based, bool):
        raise TypeError("wick_based must be boolean")
    if not isinstance(candles, Sequence):
        raise TypeError("candles must be a sequence of Candle objects")
    if any(not isinstance(candle, Candle) for candle in candles):
        raise TypeError("candles must contain Candle objects")

    try:
        level_value = float(level)
        tolerance_value = float(tolerance)
    except OverflowError as exc:
        raise ValueError("level and tolerance must be finite") from exc

    if not isfinite(level_value):
        raise ValueError("level must be finite")
    if not isfinite(tolerance_value) or tolerance_value < 0:
        raise ValueError("tolerance must be finite and non-negative")

    touches: list[Touch] = []
    for index, candle in enumerate(candles):
        if wick_based:
            distance = (
                0.0
                if candle.low <= level_value <= candle.high
                else min(
                    abs(candle.low - level_value),
                    abs(candle.high - level_value),
                )
            )
        else:
            distance = abs(candle.close - level_value)

        if distance <= tolerance_value:
            touches.append(
                Touch(index, candle.timestamp, level_value, float(distance))
            )

    return tuple(touches)
