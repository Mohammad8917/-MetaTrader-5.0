"""Close-confirmed BOS/CHOCH against previously confirmed pivots."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from analysis.structure.trend import Trend
from analysis.swings.pivots import Pivot, PivotKind
from core.contracts import Candle


class BreakKind(StrEnum):
    BOS = "bos"
    CHOCH = "choch"


@dataclass(frozen=True, slots=True)
class StructureBreak:
    index: int
    timestamp: object
    direction: str
    kind: BreakKind
    level: float
    pivot_index: int


def detect_structure_breaks(
    candles: Sequence[Candle],
    pivots: Sequence[Pivot],
    initial_trend: Trend = Trend.UNKNOWN,
) -> tuple[StructureBreak, ...]:
    """Detect close-confirmed breaks of pivots confirmed before each candle."""
    if not isinstance(initial_trend, Trend):
        raise ValueError("initial_trend must be Trend")

    if not isinstance(candles, Sequence):
        raise TypeError("candles must be a sequence of Candle objects")
    if not isinstance(pivots, Sequence):
        raise TypeError("pivots must be a sequence of Pivot objects")
    if any(not isinstance(candle, Candle) for candle in candles):
        raise TypeError("candles must contain Candle objects")
    if any(not isinstance(pivot, Pivot) for pivot in pivots):
        raise TypeError("pivots must contain Pivot objects")
    if any(
        candles[index].timestamp <= candles[index - 1].timestamp
        for index in range(1, len(candles))
    ):
        raise ValueError("candles must be chronological")
    if any(
        pivots[index].confirmation_index
        < pivots[index - 1].confirmation_index
        for index in range(1, len(pivots))
    ):
        raise ValueError("pivots must be ordered by confirmation index")
    pivot_keys = [(pivot.index, pivot.kind) for pivot in pivots]
    if len(set(pivot_keys)) != len(pivot_keys):
        raise ValueError("pivot index and kind pairs must be unique")

    bias = initial_trend
    used: set[tuple[int, PivotKind]] = set()
    events: list[StructureBreak] = []

    for index, candle in enumerate(candles):
        ready = [
            pivot
            for pivot in pivots
            if pivot.confirmation_index < index
            and (pivot.index, pivot.kind) not in used
        ]
        broken_highs = [
            pivot
            for pivot in ready
            if pivot.kind is PivotKind.HIGH and candle.close > pivot.price
        ]
        broken_lows = [
            pivot
            for pivot in ready
            if pivot.kind is PivotKind.LOW and candle.close < pivot.price
        ]

        choices: list[tuple[str, Pivot]] = []
        if broken_highs:
            choices.append(("bullish", max(broken_highs, key=lambda pivot: pivot.price)))
        if broken_lows:
            choices.append(("bearish", min(broken_lows, key=lambda pivot: pivot.price)))

        for direction, pivot in choices:
            trend_changed = (
                bias is Trend.BEARISH and direction == "bullish"
            ) or (
                bias is Trend.BULLISH and direction == "bearish"
            )
            events.append(
                StructureBreak(
                    index=index,
                    timestamp=candle.timestamp,
                    direction=direction,
                    kind=BreakKind.CHOCH if trend_changed else BreakKind.BOS,
                    level=pivot.price,
                    pivot_index=pivot.index,
                )
            )
            used.add((pivot.index, pivot.kind))
            bias = Trend.BULLISH if direction == "bullish" else Trend.BEARISH

    return tuple(events)
