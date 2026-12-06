"""Bounded exponential-backoff timing policy.

Responsibility: validate retry settings and calculate retry delays only.
Version: v1.00
Python: 3.13.17+
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class ReconnectPolicy:
    max_attempts: int = 5
    initial_delay_seconds: float = 1.0
    max_delay_seconds: float = 30.0
    multiplier: float = 2.0

    def __post_init__(self) -> None:
        if isinstance(self.max_attempts, bool) or not isinstance(self.max_attempts, int):
            raise ValueError("max_attempts must be an integer")
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        for field_name in ("initial_delay_seconds", "max_delay_seconds", "multiplier"):
            value = getattr(self, field_name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{field_name} must be a finite number")
            try:
                normalized = float(value)
            except (OverflowError, TypeError, ValueError) as exc:
                raise ValueError(f"{field_name} must be a finite number") from exc
            if not isfinite(normalized):
                raise ValueError(f"{field_name} must be finite")
            object.__setattr__(self, field_name, normalized)
        if self.initial_delay_seconds < 0 or self.max_delay_seconds < 0:
            raise ValueError("Retry delays cannot be negative")
        if self.multiplier < 1:
            raise ValueError("multiplier must be at least 1")

    def delay_for(self, failed_attempt: int) -> float:
        if isinstance(failed_attempt, bool) or not isinstance(failed_attempt, int):
            raise ValueError("failed_attempt must be an integer")
        if not 1 <= failed_attempt <= self.max_attempts:
            raise ValueError("failed_attempt must be within the configured attempt limit")
        if self.initial_delay_seconds == 0 or self.max_delay_seconds == 0:
            return 0.0
        if self.initial_delay_seconds >= self.max_delay_seconds:
            return self.max_delay_seconds
        try:
            delay = self.initial_delay_seconds * self.multiplier ** (failed_attempt - 1)
        except OverflowError:
            return self.max_delay_seconds
        return min(delay, self.max_delay_seconds)
