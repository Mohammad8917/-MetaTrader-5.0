"""Fit a straight line through the latest two confirmed same-kind pivots."""
from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

from analysis.swings.pivots import Pivot, PivotKind


@dataclass(frozen=True, slots=True)
class Trendline:
    kind: PivotKind
    start_index: int
    end_index: int
    start_price: float
    end_price: float
    slope: float
    intercept: float

    def value_at(self, index: int) -> float:
        if isinstance(index, bool) or not isinstance(index, int):
            raise ValueError("index must be integer")
        try:
            value = self.slope * index + self.intercept
        except OverflowError as exc:
            raise ValueError(
                "trendline value is outside the finite numeric range"
            ) from exc
        if not isfinite(value):
            raise ValueError("trendline value is outside the finite numeric range")
        return value


def _finite_price(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("pivot price must be finite")
    try:
        normalized = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError("pivot price must be finite") from exc
    if not isfinite(normalized):
        raise ValueError("pivot price must be finite")
    return normalized


def fit_trendline(pivots: Sequence[Pivot], kind: PivotKind) -> Trendline:
    """Fit the latest two pivots of the requested kind in ascending index order."""
    if not isinstance(kind, PivotKind):
        raise ValueError("kind must be PivotKind")
    if not isinstance(pivots, Sequence):
        raise TypeError("pivots must be a sequence of Pivot objects")
    if any(not isinstance(pivot, Pivot) for pivot in pivots):
        raise TypeError("pivots must contain Pivot objects")

    points = []
    for pivot in pivots:
        if isinstance(pivot.index, bool) or not isinstance(pivot.index, int):
            raise ValueError("pivot index must be a non-negative integer")
        if pivot.index < 0:
            raise ValueError("pivot index must be a non-negative integer")
        if pivot.kind is kind:
            points.append((pivot, _finite_price(pivot.price)))
    points.sort(key=lambda point: point[0].index)
    if any(
        points[index][0].confirmation_index
        < points[index - 1][0].confirmation_index
        for index in range(1, len(points))
    ):
        raise ValueError("pivot confirmations must follow pivot index order")
    if len(points) < 2:
        raise ValueError("two matching pivots required")

    (start, start_price), (end, end_price) = points[-2:]
    index_delta = end.index - start.index
    if index_delta <= 0:
        raise ValueError("pivot indices must increase")

    try:
        slope = end_price / index_delta - start_price / index_delta
        intercept = start_price - slope * start.index
    except OverflowError as exc:
        raise ValueError(
            "trendline coefficients are outside the finite numeric range"
        ) from exc
    if not isfinite(slope) or not isfinite(intercept):
        raise ValueError("trendline coefficients must remain finite")

    return Trendline(
        kind,
        start.index,
        end.index,
        start_price,
        end_price,
        slope,
        intercept,
    )
