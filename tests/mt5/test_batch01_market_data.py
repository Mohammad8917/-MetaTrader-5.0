"""Batch 01 tests for MT5 time, timeframe, rates, ticks and validation adapters."""

from datetime import UTC, datetime, timedelta, timezone
from fractions import Fraction
from types import SimpleNamespace

import pytest

from core.contracts import Candle, Tick
from core.errors import DataValidationError
from mt5.market_data.adaptive_lookback import AdaptiveLookback
from mt5.market_data.candles import candle_from_mt5, candles_from_mt5
from mt5.market_data.ticks import tick_from_mt5, ticks_from_mt5
from mt5.market_data.timeframes import Timeframe, normalize_timeframe
from mt5.market_data.timeutil import from_epoch_seconds, to_utc
from mt5.market_data.validator import validate_candles

T0 = datetime(2026, 1, 1, tzinfo=UTC)
RATE = {"time": 1767225600, "open": 1, "high": 2, "low": 0, "close": 1.5,
        "tick_volume": 10, "spread": 2, "real_volume": 5}


@pytest.mark.parametrize("args", [
    {"minimum_bars": 0}, {"minimum_bars": 10, "maximum_bars": 9},
    {"minimum_bars": True}, {"growth_factor": 1},
    {"growth_factor": float("inf")}, {"growth_factor": True},
    {"growth_factor": 10**1000},
])
def test_adaptive_lookback_rejects_invalid_configuration(args):
    with pytest.raises(ValueError):
        AdaptiveLookback(**args)


def test_adaptive_lookback_allows_equal_minimum_and_maximum_bounds():
    fixed = AdaptiveLookback(100, 100, 2)
    assert fixed.next_size(1, data_insufficient=False) == 100
    assert fixed.next_size(100, data_insufficient=True) == 100


def test_adaptive_lookback_growth_caps_and_non_growth_paths():
    policy = AdaptiveLookback(100, 500, 2)
    assert policy.growth_factor == 2.0
    assert isinstance(policy.growth_factor, float)
    assert policy.next_size(0, data_insufficient=True) == 100
    assert policy.next_size(100, data_insufficient=True) == 200
    assert policy.next_size(300, data_insufficient=True) == 500
    assert policy.next_size(500, data_insufficient=True) == 500
    assert policy.next_size(50, data_insufficient=False) == 100
    assert policy.next_size(900, data_insufficient=False) == 500
    assert policy.next_size(200, data_insufficient=False) == 200
    assert AdaptiveLookback(10, 100, 1.1).next_size(90, data_insufficient=True) == 99
    huge_policy = AdaptiveLookback(1, 10**1000, 1.5)
    assert huge_policy.next_size(10**500, data_insufficient=True) == (3 * 10**500) // 2
    for current, insufficient in [(True, True), (-1, True), (1, 1)]:
        with pytest.raises(ValueError):
            policy.next_size(current, data_insufficient=insufficient)


def test_epoch_and_utc_conversions_and_errors():
    assert from_epoch_seconds(0) == datetime(1970, 1, 1, tzinfo=UTC)
    assert from_epoch_seconds(1767225600.5).microsecond == 500000
    assert from_epoch_seconds(Fraction(1, 2)).microsecond == 500000
    assert to_utc(T0) == T0
    with pytest.raises(ValueError):
        from_epoch_seconds(True)
    with pytest.raises(ValueError):
        from_epoch_seconds(float("nan"))
    with pytest.raises(ValueError):
        from_epoch_seconds(10**100)
    with pytest.raises(ValueError):
        from_epoch_seconds(Fraction(10**1000, 1))
    with pytest.raises(ValueError):
        to_utc("2026-01-01")
    with pytest.raises(ValueError):
        to_utc(datetime(2026, 1, 1))
    unrepresentable = datetime.min.replace(tzinfo=timezone(timedelta(hours=1)))
    with pytest.raises(ValueError):
        to_utc(unrepresentable)


@pytest.mark.parametrize("value, expected", [
    ("m1", Timeframe.M1), (" H4 ", Timeframe.H4),
    (Timeframe.D1, Timeframe.D1), ("mn1", Timeframe.MN1),
])
def test_timeframe_normalization(value, expected):
    assert normalize_timeframe(value) is expected


@pytest.mark.parametrize("value", ["", "H5", "M60", None, 1])
def test_timeframe_rejects_unsupported_values(value):
    with pytest.raises(ValueError):
        normalize_timeframe(value)


def test_candle_mapping_from_mapping_and_object_and_defaults():
    candle = candle_from_mt5(RATE)
    assert isinstance(candle, Candle) and candle.timestamp == T0
    assert candle.tick_volume == 10 and candle.real_volume == 5
    sparse = {k: v for k, v in RATE.items() if k not in {"tick_volume", "spread", "real_volume"}}
    assert candle_from_mt5(sparse).tick_volume == 0
    obj = SimpleNamespace(**RATE)
    assert candle_from_mt5(obj).close == 1.5
    assert candles_from_mt5([RATE, RATE]) == (candle, candle)
    assert candles_from_mt5(iter([RATE]))[0] == candle
    assert candles_from_mt5([]) == ()


@pytest.mark.parametrize("record", [
    {}, {"time": 1}, {"time": 1, "open": 1, "high": 2, "low": 0},
    {**RATE, "tick_volume": 1.5}, {**RATE, "spread": True},
    {**RATE, "high": 0}, {**RATE, "time": float("nan")},
])
def test_candle_mapping_rejects_missing_or_invalid_fields(record):
    with pytest.raises(DataValidationError):
        candle_from_mt5(record)


def test_candle_collection_rejects_non_iterable():
    with pytest.raises(DataValidationError):
        candles_from_mt5(None)


def test_tick_mapping_millisecond_seconds_and_volume_fallbacks():
    ms = {"time_msc": 1767225600123, "bid": 1.1, "ask": 1.2,
          "last": 1.15, "volume_real": 2.5, "volume": 3}
    tick = tick_from_mt5(ms)
    assert isinstance(tick, Tick)
    assert tick.timestamp.microsecond == 123000
    assert tick.volume == 2.5
    seconds = {"time": 1767225600, "bid": 1, "ask": 2, "volume": 4}
    assert tick_from_mt5(seconds).volume == 4
    assert tick_from_mt5({**seconds, "volume_real": None}).volume == 4
    assert ticks_from_mt5([ms, seconds])[0] == tick
    assert ticks_from_mt5([]) == ()


@pytest.mark.parametrize("record", [
    {}, {"bid": 1, "ask": 2}, {"time": 1, "bid": 1},
    {"time_msc": True, "bid": 1, "ask": 2},
    {"time": 1, "bid": 2, "ask": 1},
    {"time": 1, "bid": 1, "ask": 2, "volume": -1},
])
def test_tick_mapping_rejects_invalid_fields(record):
    with pytest.raises((DataValidationError, ValueError)):
        tick_from_mt5(record)


def test_tick_collection_rejects_non_iterable():
    with pytest.raises(DataValidationError):
        ticks_from_mt5(None)


def test_candle_series_validation_order_type_and_flag():
    first = candle_from_mt5(RATE)
    second = Candle(T0.replace(minute=1), 1, 2, 0, 1)
    assert validate_candles([first, second]) is None
    assert validate_candles([second, first], require_chronological=False) is None
    for series in ([], "bad", b"bad", [first, first], [first, object()]):
        with pytest.raises(DataValidationError):
            validate_candles(series)
    with pytest.raises(DataValidationError):
        validate_candles([first], require_chronological=1)
    with pytest.raises(DataValidationError):
        validate_candles([second, first])


def test_tick_mapping_reads_object_attributes_and_optional_defaults():
    milliseconds = SimpleNamespace(
        time_msc=1767225600123,
        bid=1.1,
        ask=1.2,
        last=1.15,
        volume_real=2.5,
    )
    tick = tick_from_mt5(milliseconds)
    assert tick.timestamp.microsecond == 123000
    assert tick.bid == 1.1 and tick.ask == 1.2
    assert tick.last == 1.15 and tick.volume == 2.5

    seconds = SimpleNamespace(time=1767225600, bid=1.0, ask=1.1)
    fallback = tick_from_mt5(seconds)
    assert fallback.timestamp == T0
    assert fallback.last == 0.0 and fallback.volume == 0.0


def test_market_data_adapters_chain_vendor_record_access_failures():
    class BrokenCandleRecord:
        def __getitem__(self, key):
            if key == "open":
                raise RuntimeError("vendor candle accessor failed")
            return RATE[key]

    with pytest.raises(DataValidationError, match="invalid field values") as candle_error:
        candle_from_mt5(BrokenCandleRecord())
    assert isinstance(candle_error.value.__cause__, RuntimeError)

    class BrokenTickRecord:
        def __getitem__(self, key):
            if key == "bid":
                raise OSError("vendor tick accessor failed")
            return {"time": 1767225600, "ask": 1.2}[key]

    with pytest.raises(DataValidationError, match="invalid field values") as tick_error:
        tick_from_mt5(BrokenTickRecord())
    assert isinstance(tick_error.value.__cause__, OSError)


@pytest.mark.parametrize(
    ("adapter", "failure_type"),
    [
        (candles_from_mt5, RuntimeError),
        (candles_from_mt5, ValueError),
        (candles_from_mt5, OverflowError),
        (ticks_from_mt5, RuntimeError),
        (ticks_from_mt5, ValueError),
        (ticks_from_mt5, OverflowError),
    ],
)
def test_market_data_collection_adapters_chain_vendor_iteration_failures(
    adapter,
    failure_type,
):
    class BrokenRecords:
        def __iter__(self):
            raise failure_type("vendor iterator failed")

    with pytest.raises(DataValidationError, match="must be iterable") as captured:
        adapter(BrokenRecords())
    assert isinstance(captured.value.__cause__, failure_type)
