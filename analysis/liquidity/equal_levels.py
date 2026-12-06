"""Group confirmed highs and lows into equal liquidity references."""
from collections.abc import Sequence
from dataclasses import dataclass
from math import fsum, isfinite

from analysis.swings.pivots import Pivot, PivotKind


@dataclass(frozen=True, slots=True)
class EqualLevel:
    kind: PivotKind
    price: float
    pivot_indices: tuple[int, ...]
    tolerance: float


def _finite_number(value: object, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a finite number")
    try:
        normalized = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a finite number") from exc
    if not isfinite(normalized):
        raise ValueError(f"{field_name} must be finite")
    return normalized


def find_equal_levels(
    pivots: Sequence[Pivot],
    tolerance: float,
    min_touches: int = 2,
) -> tuple[EqualLevel, ...]:
    """Group same-kind pivots whose adjacent price gaps fit the tolerance."""
    tolerance_value = _finite_number(tolerance, "tolerance")
    if tolerance_value < 0:
        raise ValueError("invalid tolerance")
    if (
        isinstance(min_touches, bool)
        or not isinstance(min_touches, int)
        or min_touches < 2
    ):
        raise ValueError("min_touches must be at least two")
    if not isinstance(pivots, Sequence):
        raise TypeError("pivots must be a sequence of Pivot objects")
    if any(not isinstance(pivot, Pivot) for pivot in pivots):
        raise TypeError("pivots must contain Pivot objects")
    pivot_keys = [(pivot.index, pivot.kind) for pivot in pivots]
    if len(set(pivot_keys)) != len(pivot_keys):
        raise ValueError("pivot index and kind pairs must be unique")

    prices = {
        id(pivot): _finite_number(pivot.price, "pivot price")
        for pivot in pivots
    }
    output = []
    for kind in (PivotKind.HIGH, PivotKind.LOW):
        points = sorted(
            (pivot for pivot in pivots if pivot.kind is kind),
            key=lambda pivot: prices[id(pivot)],
        )
        groups: list[list[Pivot]] = []
        for pivot in points:
            price = prices[id(pivot)]
            if (
                not groups
                or price - prices[id(groups[-1][-1])] > tolerance_value
            ):
                groups.append([pivot])
            else:
                groups[-1].append(pivot)

        for group in groups:
            if len(group) >= min_touches:
                group_prices = [prices[id(pivot)] for pivot in group]
                mean_price = fsum(
                    price / len(group_prices) for price in group_prices
                )
                output.append(
                    EqualLevel(
                        kind,
                        mean_price,
                        tuple(sorted(pivot.index for pivot in group)),
                        tolerance_value,
                    )
                )
    return tuple(sorted(output, key=lambda level: (level.kind.value, level.price)))
