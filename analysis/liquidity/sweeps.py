"""Detect wick-through and same-candle close-reclaim liquidity sweeps."""
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from numbers import Real

from analysis.liquidity.equal_levels import EqualLevel
from analysis.swings.pivots import PivotKind
from core.contracts import Candle


@dataclass(frozen=True, slots=True)
class LiquiditySweep:
    index: int
    timestamp: datetime
    direction: str
    level: float
    extreme: float
    overshoot: float
    reference: EqualLevel


def detect_liquidity_sweeps(
    candles: Sequence[Candle],
    levels: Sequence[EqualLevel],
) -> tuple[LiquiditySweep, ...]:
    """Detect a sweep only when the same candle closes back through its level."""
    if isinstance(candles, (str, bytes)) or not isinstance(candles, Sequence):
        raise TypeError("candles must be a sequence of Candle objects")
    if isinstance(levels, (str, bytes)) or not isinstance(levels, Sequence):
        raise TypeError("levels must be a sequence of EqualLevel objects")
    if any(not isinstance(candle, Candle) for candle in candles):
        raise TypeError("candles must contain Candle objects")
    if any(not isinstance(level, EqualLevel) for level in levels):
        raise TypeError("levels must contain EqualLevel objects")
    if any(
        candles[index].timestamp <= candles[index - 1].timestamp
        for index in range(1, len(candles))
    ):
        raise ValueError("candles must be chronological")

    normalized_levels: list[tuple[EqualLevel, float]] = []
    for level in levels:
        if not isinstance(level.kind, PivotKind):
            raise ValueError("liquidity level kind must be PivotKind")
        if isinstance(level.price, bool) or not isinstance(level.price, Real):
            raise ValueError("liquidity level price must be finite")
        try:
            price = float(level.price)
        except (OverflowError, TypeError, ValueError) as exc:
            raise ValueError("liquidity level price must be finite") from exc
        if not isfinite(price):
            raise ValueError("liquidity level price must be finite")
        normalized_levels.append((level, price))

    events: list[LiquiditySweep] = []
    for index, candle in enumerate(candles):
        for reference, price in normalized_levels:
            if (
                reference.kind is PivotKind.HIGH
                and candle.high > price
                and candle.close < price
            ):
                extreme = candle.high
                direction = "buy_side"
                overshoot = extreme - price
            elif (
                reference.kind is PivotKind.LOW
                and candle.low < price
                and candle.close > price
            ):
                extreme = candle.low
                direction = "sell_side"
                overshoot = price - extreme
            else:
                continue

            if not isfinite(overshoot):
                raise ValueError("liquidity sweep overshoot must remain finite")
            events.append(
                LiquiditySweep(
                    index,
                    candle.timestamp,
                    direction,
                    price,
                    extreme,
                    overshoot,
                    reference,
                )
            )
    return tuple(events)
