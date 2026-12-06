"""Conversion of MT5 tick records into canonical ticks.

Responsibility: map MT5 tick records into Tick contracts, preserving millisecond time.
Version: v1.00
Python: 3.13.17+
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from numbers import Real
from typing import Any

from core.contracts import Tick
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
        raise DataValidationError(f"MT5 tick record is missing {key!r}")
    return value


def tick_from_mt5(record: Any) -> Tick:
    try:
        milliseconds = _field(record, "time_msc", None)
        if milliseconds is not None:
            if isinstance(milliseconds, bool) or not isinstance(milliseconds, Real):
                raise DataValidationError("MT5 tick field 'time_msc' must be a real number")
            timestamp_value = milliseconds / 1000
        else:
            timestamp_value = _field(record, "time")
        volume_real = _field(record, "volume_real", None)
        volume = volume_real if volume_real is not None else _field(record, "volume", 0.0)
        return Tick(
            timestamp=from_epoch_seconds(timestamp_value),
            bid=_field(record, "bid"),
            ask=_field(record, "ask"),
            last=_field(record, "last", 0.0),
            volume=volume,
        )
    except DataValidationError:
        raise
    except (OSError, RuntimeError, TypeError, ValueError, OverflowError) as exc:
        raise DataValidationError("MT5 tick record contains invalid field values") from exc


def ticks_from_mt5(records: Iterable[Any]) -> tuple[Tick, ...]:
    try:
        return tuple(tick_from_mt5(record) for record in records)
    except DataValidationError:
        raise
    except (OSError, OverflowError, RuntimeError, TypeError, ValueError) as exc:
        raise DataValidationError("MT5 tick records must be iterable") from exc
