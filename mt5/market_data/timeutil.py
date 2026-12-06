"""UTC conversion utilities for MT5 timestamps.

Responsibility: convert epoch values and aware datetimes to UTC only.
Version: v1.00
Python: 3.13.17+
"""
from datetime import UTC, datetime
from math import isfinite
from numbers import Real


def from_epoch_seconds(value: Real) -> datetime:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError("Epoch timestamp must be a real number")
    try:
        seconds = float(value)
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError("Epoch timestamp must be a finite real number") from exc
    if not isfinite(seconds):
        raise ValueError("Epoch timestamp must be finite")
    try:
        return datetime.fromtimestamp(seconds, tz=UTC)
    except (OverflowError, OSError, ValueError) as exc:
        raise ValueError("Epoch timestamp is outside the supported datetime range") from exc


def to_utc(value: datetime) -> datetime:
    if not isinstance(value, datetime):
        raise ValueError("value must be a datetime")
    try:
        offset = value.utcoffset()
    except (OverflowError, OSError, TypeError, ValueError) as exc:
        raise ValueError("Datetime has an invalid timezone offset") from exc
    if value.tzinfo is None or offset is None:
        raise ValueError("Naive datetime is not accepted")
    try:
        return value.astimezone(UTC)
    except (OverflowError, OSError, TypeError, ValueError) as exc:
        raise ValueError("Datetime cannot be represented in UTC") from exc
