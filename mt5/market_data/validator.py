"""Structural and temporal validation for canonical candle sequences.

Responsibility: validate candle-series type and timestamp ordering only.
Version: v1.00
Python: 3.13.17+
"""
from __future__ import annotations

from collections.abc import Sequence

from core.contracts import Candle
from core.errors import DataValidationError


def validate_candles(
    candles: Sequence[Candle], *, require_chronological: bool = True
) -> None:
    if isinstance(candles, (str, bytes)) or not isinstance(candles, Sequence):
        raise DataValidationError("Candle series must be a sequence")
    if not candles:
        raise DataValidationError("Candle series is empty")
    if not isinstance(require_chronological, bool):
        raise DataValidationError("require_chronological must be a boolean")
    previous = None
    for index, candle in enumerate(candles):
        if not isinstance(candle, Candle):
            raise DataValidationError(f"Item {index} is not a Candle")
        if require_chronological and previous is not None and candle.timestamp <= previous:
            raise DataValidationError("Candle timestamps must be strictly increasing")
        previous = candle.timestamp
