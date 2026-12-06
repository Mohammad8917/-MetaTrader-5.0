"""Batch 01 tests for immutable core contracts, events, errors and statuses."""

import os
import time
from datetime import UTC, datetime, timedelta, timezone, tzinfo
from enum import StrEnum
from fractions import Fraction

import pytest

from core.contracts import Candle, SymbolMetadata, Tick
from core.errors import (
    ApplicationError,
    ConfigurationError,
    DataValidationError,
    MT5OperationError,
    MT5UnavailableError,
)
from core.events import DomainEvent
from core.status import ComponentStatus

T0 = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.mark.parametrize("factory", [
    lambda: Candle(T0, 1, 2, 0, 1),
    lambda: Candle(T0, 1, 2, 0, 1, tick_volume=3, spread=2, real_volume=1),
])
def test_candle_accepts_valid_ohlc_and_normalizes_utc(factory):
    candle = factory()
    assert candle.timestamp == T0
    assert candle.high == 2.0 and candle.low == 0.0
    assert isinstance(candle.tick_volume, int)


def test_candle_utc_conversion_and_immutability():
    local = timezone(timedelta(hours=3))
    candle = Candle(T0.astimezone(local), 1, 2, 0, 1)
    assert candle.timestamp == T0
    with pytest.raises((AttributeError, TypeError)):
        candle.close = 9


def test_utc_contract_rejects_missing_offset_and_uses_utc_not_local_time(monkeypatch):
    if not hasattr(time, "tzset"):
        pytest.skip("Changing the process timezone requires time.tzset")
    previous_timezone = os.environ.get("TZ")
    monkeypatch.setenv("TZ", "EST5")
    time.tzset()
    try:
        local = timezone(timedelta(hours=3))
        candle = Candle(T0.astimezone(local), 1, 2, 0, 1)
        assert candle.timestamp == T0
        assert candle.timestamp.tzinfo is UTC
        class FloatingTimezone(tzinfo):
            def utcoffset(self, value):
                return None
        floating = datetime(2026, 1, 1, tzinfo=FloatingTimezone())
        with pytest.raises(ValueError):
            Candle(floating, 1, 2, 0, 1)
        with pytest.raises(ValueError):
            Tick(floating, 1, 2)
    finally:
        if previous_timezone is None:
            monkeypatch.delenv("TZ", raising=False)
        else:
            monkeypatch.setenv("TZ", previous_timezone)
        time.tzset()


def test_contract_rejects_aware_datetime_outside_utc_range():

    unrepresentable = datetime.min.replace(tzinfo=timezone(timedelta(hours=1)))
    with pytest.raises(ValueError):
        Candle(unrepresentable, 1, 2, 0, 1)
    with pytest.raises(ValueError):
        Tick(unrepresentable, 1, 2)


@pytest.mark.parametrize("kwargs", [
    {"timestamp": "2026-01-01", "open": 1, "high": 2, "low": 0, "close": 1},
    {"timestamp": datetime(2026, 1, 1), "open": 1, "high": 2, "low": 0, "close": 1},
    {"timestamp": T0, "open": True, "high": 2, "low": 0, "close": 1},
    {"timestamp": T0, "open": float("nan"), "high": 2, "low": 0, "close": 1},
    {"timestamp": T0, "open": Fraction(10**1000, 1), "high": 2, "low": 0, "close": 1},
    {"timestamp": T0, "open": 1, "high": 0, "low": 0, "close": 1},
    {"timestamp": T0, "open": 1, "high": 2, "low": 2, "close": 1},
    {"timestamp": T0, "open": 1, "high": 2, "low": 0, "close": 1, "spread": -1},
    {"timestamp": T0, "open": 1, "high": 2, "low": 0, "close": 1, "real_volume": True},
])
def test_candle_rejects_invalid_values(kwargs):
    with pytest.raises(ValueError):
        Candle(**kwargs)


def test_tick_validation_and_bid_ask_rule():
    tick = Tick(T0, 1.1, 1.2, last=1.15, volume=2)
    assert tick.bid == 1.1 and tick.ask == 1.2
    assert Tick(T0, 0, 0).ask == 0
    with pytest.raises(ValueError):
        Tick(T0, 1.2, 1.1)
    with pytest.raises(ValueError):
        Tick(T0, 1, 2, volume=-1)
    with pytest.raises(ValueError):
        Tick(T0, float("inf"), 2)


def test_symbol_metadata_validation():
    meta = SymbolMetadata(" EURUSD ", 5, 0.00001, 0.00001, 100000, "EUR", "USD", "USD")
    assert meta.name == " EURUSD " and meta.digits == 5
    with pytest.raises(ValueError):
        SymbolMetadata("", 5, 0.1)
    with pytest.raises(ValueError):
        SymbolMetadata("X", True, 0.1)
    with pytest.raises(ValueError):
        SymbolMetadata("X", 2, 0)
    with pytest.raises(ValueError):
        SymbolMetadata("X", 2, -0.1)
    with pytest.raises(ValueError):
        SymbolMetadata("X", 2, 0.1, trade_tick_size=float("nan"))
    with pytest.raises(ValueError):
        SymbolMetadata("X", 2, 0.1, currency_base=3)


def test_domain_event_normalizes_and_recursively_freezes_payload():
    source = {"nested": {"items": [1, {"x": 2}]}, "set": {3, 4}}
    event = DomainEvent("  quote.updated  ", source, T0, " event-1 ")
    assert event.event_type == "quote.updated"
    assert event.event_id == "event-1"
    assert event.occurred_at == T0
    with pytest.raises(TypeError):
        event.payload["new"] = 1
    with pytest.raises(TypeError):
        event.payload["nested"]["new"] = 1
    assert event.payload["nested"]["items"][1]["x"] == 2
    assert isinstance(event.payload["set"], frozenset)
    source["nested"]["items"].append(3)
    assert len(event.payload["nested"]["items"]) == 2


def test_domain_event_rejects_aware_datetime_outside_utc_range():

    unrepresentable = datetime.min.replace(tzinfo=timezone(timedelta(hours=1)))
    with pytest.raises(ValueError):
        DomainEvent("quote.updated", occurred_at=unrepresentable)


@pytest.mark.parametrize("kwargs", [
    {"event_type": ""}, {"event_type": 1}, {"event_id": ""},
    {"payload": []}, {"occurred_at": "now"},
    {"occurred_at": datetime(2026, 1, 1)},
])
def test_domain_event_rejects_invalid_envelope(kwargs):
    args = {"event_type": "valid", "occurred_at": T0}
    args.update(kwargs)
    with pytest.raises(ValueError):
        DomainEvent(**args)


def test_status_enum_and_exception_hierarchy():
    assert issubclass(ComponentStatus, StrEnum)
    assert {s.value for s in ComponentStatus} == {
        "initializing", "ready", "degraded", "unavailable", "stopped"
    }
    assert issubclass(MT5UnavailableError, ApplicationError)
    assert issubclass(MT5OperationError, ApplicationError)
    assert issubclass(DataValidationError, ValueError)
    assert issubclass(ConfigurationError, ValueError)
