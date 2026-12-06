"""Strict non-repainting local pivot detection."""
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from math import isfinite
from numbers import Real

from core.contracts import Candle


class PivotKind(StrEnum):
    HIGH = "high"
    LOW = "low"


@dataclass(frozen=True, slots=True)
class Pivot:
    index: int
    confirmation_index: int
    timestamp: object
    price: float
    kind: PivotKind

    def __post_init__(self) -> None:
        for field_name in ("index", "confirmation_index"):
            value = getattr(self, field_name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{field_name} must be a non-negative integer")
        if self.confirmation_index <= self.index:
            raise ValueError("confirmation_index must follow the pivot index")
        if not isinstance(self.kind, PivotKind):
            raise ValueError("kind must be PivotKind")
        if isinstance(self.price, bool) or not isinstance(self.price, Real):
            raise ValueError("pivot price must be a finite real number")
        try:
            price = float(self.price)
        except (OverflowError, TypeError, ValueError) as exc:
            raise ValueError("pivot price must be a finite real number") from exc
        if not isfinite(price):
            raise ValueError("pivot price must be finite")
        object.__setattr__(self, "price", price)


def detect_pivots(
    candles: Sequence[Candle],
    left_bars: int = 2,
    right_bars: int = 2,
) -> tuple[Pivot, ...]:
    """Detect strict local highs/lows only after all right-side bars close."""
    for width in (left_bars, right_bars):
        if isinstance(width, bool) or not isinstance(width, int) or width < 1:
            raise ValueError("pivot widths must be positive")
    if not isinstance(candles, Sequence):
        raise TypeError("candles must be a sequence of Candle objects")
    if any(not isinstance(candle, Candle) for candle in candles):
        raise TypeError("candles must contain Candle objects")
    if any(
        candles[index].timestamp <= candles[index - 1].timestamp
        for index in range(1, len(candles))
    ):
        raise ValueError("candles must be chronological")

    output = []
    for index in range(left_bars, len(candles) - right_bars):
        window = candles[index - left_bars : index + right_bars + 1]
        other_candles = [
            candle
            for offset, candle in enumerate(window)
            if offset != left_bars
        ]
        candle = candles[index]
        confirmation_index = index + right_bars
        if all(candle.high > other.high for other in other_candles):
            output.append(
                Pivot(
                    index,
                    confirmation_index,
                    candle.timestamp,
                    candle.high,
                    PivotKind.HIGH,
                )
            )
        if all(candle.low < other.low for other in other_candles):
            output.append(
                Pivot(
                    index,
                    confirmation_index,
                    candle.timestamp,
                    candle.low,
                    PivotKind.LOW,
                )
            )
    return tuple(
        sorted(
            output,
            key=lambda pivot: (
                pivot.confirmation_index,
                pivot.index,
                pivot.kind.value,
            ),
        )
    )
