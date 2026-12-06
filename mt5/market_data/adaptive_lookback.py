"""Bounded adaptive history-depth policy.

Responsibility: calculate requested history depth without fetching market data.
Version: v1.00
Python: 3.13.17+
"""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class AdaptiveLookback:
    minimum_bars: int = 100
    maximum_bars: int = 5000
    growth_factor: float = 1.5

    def __post_init__(self) -> None:
        for name in ("minimum_bars", "maximum_bars"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{name} must be an integer")
        if self.minimum_bars < 1 or self.maximum_bars < self.minimum_bars:
            raise ValueError("Invalid lookback bounds")
        if isinstance(self.growth_factor, bool) or not isinstance(
            self.growth_factor, (int, float)
        ):
            raise ValueError("growth_factor must be a finite number greater than 1")
        try:
            growth_factor = float(self.growth_factor)
        except (OverflowError, TypeError, ValueError) as exc:
            raise ValueError(
                "growth_factor must be a finite number greater than 1"
            ) from exc
        if not isfinite(growth_factor) or growth_factor <= 1:
            raise ValueError("growth_factor must be finite and greater than 1")
        object.__setattr__(self, "growth_factor", growth_factor)

    def next_size(self, current_bars: int, *, data_insufficient: bool) -> int:
        if isinstance(current_bars, bool) or not isinstance(current_bars, int):
            raise ValueError("current_bars must be an integer")
        if current_bars < 0:
            raise ValueError("current_bars cannot be negative")
        if not isinstance(data_insufficient, bool):
            raise ValueError("data_insufficient must be a boolean")
        if not data_insufficient:
            return max(self.minimum_bars, min(current_bars, self.maximum_bars))
        if current_bars >= self.maximum_bars:
            return self.maximum_bars
        if current_bars > self.maximum_bars / self.growth_factor:
            return self.maximum_bars
        grown = max(self.minimum_bars, int(current_bars * self.growth_factor))
        return min(grown, self.maximum_bars)
