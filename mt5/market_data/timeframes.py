"""Canonical MT5 timeframe identifiers and normalization.

Responsibility: normalize timeframe names without fetching or interpreting market data.
Version: v1.00
Python: 3.13.17+
"""
from enum import StrEnum


class Timeframe(StrEnum):
    M1 = "M1"
    M2 = "M2"
    M3 = "M3"
    M4 = "M4"
    M5 = "M5"
    M6 = "M6"
    M10 = "M10"
    M12 = "M12"
    M15 = "M15"
    M20 = "M20"
    M30 = "M30"
    H1 = "H1"
    H2 = "H2"
    H3 = "H3"
    H4 = "H4"
    H6 = "H6"
    H8 = "H8"
    H12 = "H12"
    D1 = "D1"
    W1 = "W1"
    MN1 = "MN1"


def normalize_timeframe(value: str | Timeframe) -> Timeframe:
    if isinstance(value, Timeframe):
        return value
    if not isinstance(value, str):
        raise ValueError(f"Unsupported MT5 timeframe: {value!r}")
    try:
        return Timeframe(value.strip().upper())
    except ValueError as exc:
        raise ValueError(f"Unsupported MT5 timeframe: {value!r}") from exc
