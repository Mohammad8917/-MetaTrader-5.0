"""Fit a straight line through the latest two confirmed same-kind pivots."""

from collections.abc import Sequence
from dataclasses import dataclass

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
            raise TypeError("index must be an integer")
        return self.slope * index + self.intercept


def fit_trendline(pivots: Sequence[Pivot], kind: PivotKind) -> Trendline:
    """Fit the latest two pivots of the requested kind in ascending index order."""
    if not isinstance(kind, PivotKind):
        raise TypeError("kind must be a PivotKind")
    if not isinstance(pivots, Sequence):
        raise TypeError("pivots must be a sequence of Pivot objects")
    if any(not isinstance(pivot, Pivot) for pivot in pivots):
        raise TypeError("pivots must contain Pivot objects")

    points = sorted(
        (pivot for pivot in pivots if pivot.kind is kind),
        key=lambda pivot: pivot.index,
    )
    if len(points) < 2:
        raise ValueError("two matching pivots required")

    start, end = points[-2:]
    if end.index <= start.index:
        raise ValueError("pivot indices must increase")

    slope = (end.price - start.price) / (end.index - start.index)
    intercept = start.price - slope * start.index
    return Trendline(
        kind,
        start.index,
        end.index,
        start.price,
        end.price,
        slope,
        intercept,
    )
