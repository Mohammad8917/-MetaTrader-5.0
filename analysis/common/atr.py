"""Wilder ATR calculation; no structural interpretation."""
from collections.abc import Sequence
from math import fsum, isfinite

from core.contracts import Candle


def average_true_range(
    candles: Sequence[Candle], period: int = 14
) -> tuple[float | None, ...]:
    """Calculate Wilder ATR while rejecting unrepresentable true ranges."""
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be positive")
    if not isinstance(candles, Sequence):
        raise TypeError("candles must be a sequence of Candle objects")
    if any(not isinstance(candle, Candle) for candle in candles):
        raise TypeError("candles must contain Candle objects")
    if any(
        candles[index].timestamp <= candles[index - 1].timestamp
        for index in range(1, len(candles))
    ):
        raise ValueError("candles must be chronological")

    output: list[float | None] = [None] * len(candles)
    if len(candles) < period:
        return tuple(output)

    true_ranges = []
    for index, candle in enumerate(candles):
        if index == 0:
            true_range = candle.high - candle.low
        else:
            previous_close = candles[index - 1].close
            true_range = max(
                candle.high - candle.low,
                abs(candle.high - previous_close),
                abs(candle.low - previous_close),
            )
        if not isfinite(true_range):
            raise ValueError("True range exceeded the finite numeric range")
        true_ranges.append(true_range)

    value = fsum(true_range / period for true_range in true_ranges[:period])
    output[period - 1] = value
    for index in range(period, len(true_ranges)):
        value = (
            value * ((period - 1) / period)
            + true_ranges[index] / period
        )
        if not isfinite(value):
            raise ValueError("ATR calculation exceeded the finite numeric range")
        output[index] = value
    return tuple(output)
