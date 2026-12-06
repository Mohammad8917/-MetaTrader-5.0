"""Immutable, validated value objects shared by application layers.

Responsibility: define canonical market-data contracts and validate their values.
Version: v1.00
Python: 3.13.17+
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from math import isfinite
from numbers import Integral, Real


def _finite_number(value: object, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{field_name} must be a real number")
    try:
        result = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a finite real number") from exc
    if not isfinite(result):
        raise ValueError(f"{field_name} must be finite")
    return result


def _non_negative_integer(value: object, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral) or value < 0:
        raise ValueError(f"{field_name} must be a non-negative integer")
    return int(value)


def _utc_datetime(value: object, field_name: str) -> datetime:
    if not isinstance(value, datetime):
        raise ValueError(f"{field_name} must be a datetime")
    try:
        offset = value.utcoffset()
    except (OverflowError, OSError, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} has an invalid timezone offset") from exc
    if value.tzinfo is None or offset is None:
        raise ValueError(f"{field_name} must be timezone-aware")
    try:
        return value.astimezone(UTC)
    except (OverflowError, OSError, TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} cannot be represented in UTC") from exc


@dataclass(frozen=True, slots=True)
class Candle:
    """One OHLCV bar with a UTC-aware opening timestamp."""

    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    tick_volume: int = 0
    spread: int = 0
    real_volume: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "timestamp", _utc_datetime(self.timestamp, "Candle timestamp")
        )
        for field_name in ("open", "high", "low", "close"):
            object.__setattr__(
                self,
                field_name,
                _finite_number(getattr(self, field_name), field_name),
            )
        for field_name in ("tick_volume", "spread", "real_volume"):
            object.__setattr__(
                self, field_name, _non_negative_integer(getattr(self, field_name), field_name)
            )
        if self.high < max(self.open, self.close, self.low):
            raise ValueError("Candle high is inconsistent with OHLC values")
        if self.low > min(self.open, self.close, self.high):
            raise ValueError("Candle low is inconsistent with OHLC values")


@dataclass(frozen=True, slots=True)
class Tick:
    """One market tick normalized to UTC."""

    timestamp: datetime
    bid: float
    ask: float
    last: float = 0.0
    volume: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "timestamp", _utc_datetime(self.timestamp, "Tick timestamp"))
        for field_name in ("bid", "ask", "last", "volume"):
            object.__setattr__(
                self, field_name, _finite_number(getattr(self, field_name), field_name)
            )
        if self.volume < 0:
            raise ValueError("Tick volume cannot be negative")
        if self.ask > 0 and self.bid > 0 and self.ask < self.bid:
            raise ValueError("Ask cannot be lower than bid")


@dataclass(frozen=True, slots=True)
class SymbolMetadata:
    """Broker-provided metadata for one tradable symbol."""

    name: str
    digits: int
    point: float
    trade_tick_size: float = 0.0
    trade_contract_size: float = 0.0
    currency_base: str = ""
    currency_profit: str = ""
    currency_margin: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Symbol name cannot be empty")
        object.__setattr__(self, "digits", _non_negative_integer(self.digits, "digits"))
        for field_name in ("point", "trade_tick_size", "trade_contract_size"):
            value = _finite_number(getattr(self, field_name), field_name)
            if value < 0 or (field_name == "point" and value == 0):
                raise ValueError(f"{field_name} is outside its valid range")
            object.__setattr__(self, field_name, value)
        for field_name in ("currency_base", "currency_profit", "currency_margin"):
            if not isinstance(getattr(self, field_name), str):
                raise ValueError(f"{field_name} must be a string")
