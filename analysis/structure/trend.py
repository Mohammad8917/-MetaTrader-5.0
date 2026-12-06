"""HH/HL and LH/LL trend classification from confirmed pivots."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from itertools import pairwise

from analysis.swings.pivots import Pivot, PivotKind


class Trend(StrEnum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class TrendAssessment:
    trend: Trend
    higher_highs: int
    higher_lows: int
    lower_highs: int
    lower_lows: int
    compared_swings: int


def classify_trend(
    pivots: Sequence[Pivot],
    min_swings: int = 2,
) -> TrendAssessment:
    """Classify trend from consecutive confirmed high and low pivots.

    min_swings is the minimum number of rising/falling comparisons
    required on both the high and low series before a directional trend
    can be assigned.
    """
    if (
        isinstance(min_swings, bool)
        or not isinstance(min_swings, int)
        or min_swings < 1
    ):
        raise ValueError("min_swings must be positive")

    if not isinstance(pivots, Sequence):
        raise TypeError("pivots must be a sequence of Pivot objects")
    if any(not isinstance(pivot, Pivot) for pivot in pivots):
        raise TypeError("pivots must contain Pivot objects")
    if any(
        pivots[index].confirmation_index
        < pivots[index - 1].confirmation_index
        for index in range(1, len(pivots))
    ):
        raise ValueError("pivots must be ordered by confirmation index")

    highs = [pivot.price for pivot in pivots if pivot.kind is PivotKind.HIGH]
    lows = [pivot.price for pivot in pivots if pivot.kind is PivotKind.LOW]

    higher_highs = sum(current > previous for previous, current in pairwise(highs))
    lower_highs = sum(current < previous for previous, current in pairwise(highs))
    higher_lows = sum(current > previous for previous, current in pairwise(lows))
    lower_lows = sum(current < previous for previous, current in pairwise(lows))

    compared_swings = max(0, min(len(highs) - 1, len(lows) - 1))

    if compared_swings < min_swings:
        trend = Trend.UNKNOWN
    elif (
        higher_highs >= min_swings
        and higher_lows >= min_swings
        and higher_highs > lower_highs
        and higher_lows > lower_lows
    ):
        trend = Trend.BULLISH
    elif (
        lower_highs >= min_swings
        and lower_lows >= min_swings
        and lower_highs > higher_highs
        and lower_lows > higher_lows
    ):
        trend = Trend.BEARISH
    else:
        trend = Trend.SIDEWAYS

    return TrendAssessment(
        trend=trend,
        higher_highs=higher_highs,
        higher_lows=higher_lows,
        lower_highs=lower_highs,
        lower_lows=lower_lows,
        compared_swings=compared_swings,
    )
