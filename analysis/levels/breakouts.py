"""Detect close-confirmed crossings of supplied zone boundaries."""
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from core.contracts import Candle
from analysis.levels.zones import PriceZone


@dataclass(frozen=True, slots=True)
class Breakout:
    index: int
    timestamp: datetime
    direction: str
    boundary: float
    zone: PriceZone


def detect_breakouts(
    candles: Sequence[Candle],
    zones: Sequence[PriceZone],
) -> tuple[Breakout, ...]:
    """Return close-confirmed zone crossings in chronological candle order."""
    if isinstance(candles, (str, bytes)) or not isinstance(candles, Sequence):
        raise TypeError("candles must be a sequence of Candle objects")
    if isinstance(zones, (str, bytes)) or not isinstance(zones, Sequence):
        raise TypeError("zones must be a sequence of PriceZone objects")
    if any(not isinstance(candle, Candle) for candle in candles):
        raise TypeError("candles must contain Candle objects")
    if any(not isinstance(zone, PriceZone) for zone in zones):
        raise TypeError("zones must contain PriceZone objects")
    if any(
        candles[index].timestamp <= candles[index - 1].timestamp
        for index in range(1, len(candles))
    ):
        raise ValueError("candles must be chronological")

    events: list[Breakout] = []
    for index in range(1, len(candles)):
        previous = candles[index - 1]
        current = candles[index]
        for zone in zones:
            if previous.close <= zone.upper and current.close > zone.upper:
                events.append(
                    Breakout(index, current.timestamp, "bullish", zone.upper, zone)
                )
            elif previous.close >= zone.lower and current.close < zone.lower:
                events.append(
                    Breakout(index, current.timestamp, "bearish", zone.lower, zone)
                )
    return tuple(events)
