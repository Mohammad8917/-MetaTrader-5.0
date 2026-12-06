"""Build price-zone bounds from price clusters."""
from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from numbers import Integral, Real

from analysis.levels.clustering import PriceCluster


@dataclass(frozen=True, slots=True)
class PriceZone:
    lower: float
    upper: float
    center: float
    observations: int

    def __post_init__(self) -> None:
        for field_name in ("lower", "upper", "center"):
            value = getattr(self, field_name)
            if isinstance(value, bool) or not isinstance(value, Real):
                raise ValueError(f"{field_name} must be a finite real number")
            try:
                normalized = float(value)
            except (OverflowError, TypeError, ValueError) as exc:
                raise ValueError(
                    f"{field_name} must be a finite real number"
                ) from exc
            if not isfinite(normalized):
                raise ValueError(f"{field_name} must be finite")
            object.__setattr__(self, field_name, normalized)
        if self.lower > self.upper:
            raise ValueError("zone lower bound cannot exceed upper bound")
        if not self.lower <= self.center <= self.upper:
            raise ValueError("zone center must lie within its bounds")
        if (
            isinstance(self.observations, bool)
            or not isinstance(self.observations, Integral)
            or self.observations < 1
        ):
            raise ValueError("zone observations must be a positive integer")
        object.__setattr__(self, "observations", int(self.observations))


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
