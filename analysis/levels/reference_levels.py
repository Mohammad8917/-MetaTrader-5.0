"""Prior rolling-window high, low and close reference values."""
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from core.contracts import Candle


@dataclass(frozen=True, slots=True)
class ReferenceLevel:
    name: str
    index: int
    timestamp: datetime
    price: float


def rolling_reference_levels(
    candles: Sequence[Candle],
    lookback: int,
) -> tuple[ReferenceLevel, ...]:
    """Build prior-window levels, excluding the candle at each output index."""
    if isinstance(lookback, bool) or not isinstance(lookback, int) or lookback < 1:
        raise ValueError("lookback must be positive")
    if isinstance(candles, (str, bytes)) or not isinstance(candles, Sequence):
        raise TypeError("candles must be a sequence of Candle objects")
    if any(not isinstance(candle, Candle) for candle in candles):
        raise TypeError("candles must contain Candle objects")
    if any(
        candles[index].timestamp <= candles[index - 1].timestamp
        for index in range(1, len(candles))
    ):
        raise ValueError("candles must be chronological")

    levels: list[ReferenceLevel] = []
    for index in range(lookback, len(candles)):
        window = candles[index - lookback : index]
        highest = max(window, key=lambda candle: candle.high)
        lowest = min(window, key=lambda candle: candle.low)
        timestamp = candles[index].timestamp
        levels.extend(
            (
                ReferenceLevel(
                    "prior_window_high", index, timestamp, highest.high
                ),
                ReferenceLevel(
                    "prior_window_low", index, timestamp, lowest.low
                ),
                ReferenceLevel(
                    "prior_close", index, timestamp, window[-1].close
                ),
            )
        )
    return tuple(levels)
