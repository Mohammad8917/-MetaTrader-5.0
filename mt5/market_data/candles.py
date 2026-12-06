"""Conversion of MT5 rate records into canonical candles.

Responsibility: map one or more MT5 OHLCV records into Candle contracts only.
Version: v1.00
Python: 3.13.17+
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from numbers import Integral
from typing import Any

from core.contracts import Candle
from core.errors import DataValidationError
from mt5.market_data.timeutil import from_epoch_seconds


_MISSING = object()


def _field(record: Any, key: str, default: Any = _MISSING) -> Any:
    if isinstance(record, Mapping):
        value = record.get(key, _MISSING)
    else:
        try:
            value = record[key]
        except (KeyError, IndexError, TypeError, AttributeError):
            value = getattr(record, key, _MISSING)
    if value is _MISSING:
        if default is not _MISSING:
            return default
        raise DataValidationError(f"MT5 candle record is missing {key!r}")
    return value


def _integer_field(record: Any, key: str) -> int:
    value = _field(record, key, 0)
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise DataValidationError(f"MT5 candle field {key!r} must be an integer")
    return int(value)


def candle_from_mt5(record: Any) -> Candle:
    try:
        timestamp = from_epoch_seconds(_field(record, "time"))
        return Candle(
            timestamp=timestamp,
            open=_field(record, "open"),
            high=_field(record, "high"),
            low=_field(record, "low"),
            close=_field(record, "close"),
            tick_volume=_integer_field(record, "tick_volume"),
            spread=_integer_field(record, "spread"),
            real_volume=_integer_field(record, "real_volume"),
        )
    except DataValidationError:
        raise
    except (OSError, RuntimeError, TypeError, ValueError, OverflowError) as exc:
        raise DataValidationError("MT5 candle record contains invalid field values") from exc


def candles_from_mt5(records: Iterable[Any]) -> tuple[Candle, ...]:
    try:
        return tuple(candle_from_mt5(record) for record in records)
    except DataValidationError:
        raise
    except (OSError, OverflowError, RuntimeError, TypeError, ValueError) as exc:
        raise DataValidationError("MT5 candle records must be iterable") from exc
