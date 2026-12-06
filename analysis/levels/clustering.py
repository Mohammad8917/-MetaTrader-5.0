"""Deterministic grouping of nearby scalar prices."""
from collections.abc import Iterable
from dataclasses import dataclass
from math import fsum, isfinite


@dataclass(frozen=True, slots=True)
class PriceCluster:
    center: float
    members: tuple[float, ...]
    lower: float
    upper: float


def _finite_float(value: object, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a finite number")
    try:
        normalized = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a finite number") from exc
    if not isfinite(normalized):
        raise ValueError(f"{field_name} must be finite")
    return normalized


def cluster_prices(
    prices: Iterable[float], tolerance: float
) -> tuple[PriceCluster, ...]:
    """Group finite prices whose adjacent sorted gaps do not exceed tolerance."""
    tolerance_value = _finite_float(tolerance, "tolerance")
    if tolerance_value < 0:
        raise ValueError("invalid tolerance")

    values = [_finite_float(price, "prices") for price in prices]
    values.sort()
    groups: list[list[float]] = []
    for value in values:
        if not groups or value - groups[-1][-1] > tolerance_value:
            groups.append([value])
        else:
            groups[-1].append(value)

    clusters = []
    for group in groups:
        divisor = len(group)
        center = fsum(value / divisor for value in group)
        clusters.append(
            PriceCluster(center, tuple(group), group[0], group[-1])
        )
    return tuple(clusters)
