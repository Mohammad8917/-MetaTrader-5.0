"""Build price-zone bounds from price clusters."""
from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

from analysis.levels.clustering import PriceCluster


@dataclass(frozen=True, slots=True)
class PriceZone:
    lower: float
    upper: float
    center: float
    observations: int


def build_zones(
    clusters: Sequence[PriceCluster], padding: float = 0.0
) -> tuple[PriceZone, ...]:
    """Build finite zone bounds from validated clusters and non-negative padding."""
    if isinstance(padding, bool) or not isinstance(padding, (int, float)):
        raise ValueError("padding must be a finite non-negative number")
    try:
        padding_value = float(padding)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError("padding must be a finite non-negative number") from exc
    if not isfinite(padding_value) or padding_value < 0:
        raise ValueError("padding must be a finite non-negative number")
    if not isinstance(clusters, Sequence):
        raise TypeError("clusters must be a sequence of PriceCluster objects")
    if any(not isinstance(cluster, PriceCluster) for cluster in clusters):
        raise TypeError("clusters must contain PriceCluster objects")

    zones = []
    for cluster in clusters:
        if isinstance(cluster.lower, bool) or isinstance(cluster.upper, bool):
            raise ValueError("cluster bounds must be finite numbers")
        try:
            lower_price = float(cluster.lower)
            upper_price = float(cluster.upper)
        except (OverflowError, TypeError, ValueError) as exc:
            raise ValueError("cluster bounds must be finite numbers") from exc
        if not isfinite(lower_price) or not isfinite(upper_price):
            raise ValueError("cluster bounds must be finite")
        if lower_price > upper_price:
            raise ValueError("cluster lower bound cannot exceed upper bound")
        lower = lower_price - padding_value
        upper = upper_price + padding_value
        center = lower_price / 2 + upper_price / 2
        if not all(isfinite(value) for value in (lower, upper, center)):
            raise ValueError("price-zone bounds must remain finite")
        zones.append(PriceZone(lower, upper, center, len(cluster.members)))
    return tuple(zones)
