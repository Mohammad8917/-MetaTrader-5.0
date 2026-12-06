"""Batch 01 tests for the read-only MT5 client and symbol discovery."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from core.contracts import SymbolMetadata
from core.errors import DataValidationError, MT5OperationError, MT5UnavailableError
from mt5.connection.client import MT5Client
from mt5.connection.reconnect import ReconnectPolicy
from mt5.symbol_metadata.discovery import SymbolDiscovery
from mt5.symbol_metadata.models import SymbolMetadata as ExportedSymbolMetadata


class FakeApi:
    def __init__(self):
        self.initialized = True
        self.terminal = SimpleNamespace(name="Terminal", build=5000)
        self.shutdown_calls = 0
        self.initialize_calls = []
        self.last = (-1, "fake error")
        self.symbol = SimpleNamespace(name="EURUSD", digits=5, point=0.00001,
                                      trade_tick_size=0.00001,
                                      trade_contract_size=100000,
                                      currency_base="EUR", currency_profit="USD",
                                      currency_margin="USD")
        self.symbols = [SimpleNamespace(name="GBPUSD"), SimpleNamespace(name="EURUSD"),
                        SimpleNamespace(name="EURUSD"), SimpleNamespace(name=None)]
    def initialize(self, **kwargs):
        self.initialize_calls.append(kwargs)
        return self.initialized
    def terminal_info(self):
        return self.terminal
    def shutdown(self):
        self.shutdown_calls += 1
    def last_error(self):
        return self.last
    def symbol_info(self, name):
        return self.symbol if name == getattr(self.symbol, "name", None) else None
    def symbols_get(self):
        return self.symbols
    def copy_rates_from(self, *args, **kwargs):
        return [{"ok": True}]


def install_api(monkeypatch, api):
    # Patch only the client module's importlib reference. Patching through a
    # dotted string can resolve mt5.connection after importlib is replaced,
    # causing pytest's resolver to receive the FakeApi object as a package.
    import mt5.connection.client as client_module

    monkeypatch.setattr(
        client_module,
        "importlib",
        SimpleNamespace(import_module=lambda name: api),
    )


def test_client_connect_idempotent_path_and_context_manager(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client(terminal_path="C:/terminal64.exe")
    client.connect()
    assert client.connected
    assert api.initialize_calls == [{"path": "C:/terminal64.exe"}]
    client.connect()
    assert len(api.initialize_calls) == 1
    assert client.call("copy_rates_from", "EURUSD") == [{"ok": True}]
    client.close()
    assert not client.connected and api.shutdown_calls == 1

    api2 = FakeApi()
    install_api(monkeypatch, api2)
    with MT5Client() as entered:
        assert entered.connected
        assert api2.initialize_calls == [{}]
    assert api2.shutdown_calls == 1


def test_client_invalid_path_and_missing_dependency(monkeypatch):
    with pytest.raises(ValueError):
        MT5Client(terminal_path=" ")
    client = MT5Client()
    def missing(_):
        raise ImportError("not installed")
    monkeypatch.setattr("mt5.connection.client.importlib.import_module", missing)
    with pytest.raises(MT5UnavailableError, match="not installed"):
        client.connect()


def test_client_initialization_false_and_exception(monkeypatch):
    api = FakeApi()
    api.initialized = False
    install_api(monkeypatch, api)
    with pytest.raises(MT5UnavailableError, match="fake error"):
        MT5Client().connect()
    api = FakeApi()
    def boom(**kwargs):
        raise RuntimeError("init")
    api.initialize = boom
    install_api(monkeypatch, api)
    with pytest.raises(MT5UnavailableError, match="raised"):
        MT5Client().connect()


def test_client_stale_connection_is_shutdown_then_reinitialized(monkeypatch):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    client.connect()
    api.terminal = None
    client.connect()
    assert api.shutdown_calls == 1
    assert len(api.initialize_calls) == 2
    assert client.connected


def test_client_health_check_failure_and_last_error_fallback(monkeypatch, caplog):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    with pytest.raises(MT5UnavailableError):
        client.require_connection()
    client.connect()
    api.terminal = None
    with pytest.raises(MT5UnavailableError, match="unavailable"):
        client.require_connection()
    assert not client.connected

    api = FakeApi()
    api.initialized = False
    api.last_error = Mock(side_effect=RuntimeError("last error"))
    install_api(monkeypatch, api)
    with caplog.at_level("WARNING", logger="mt5.connection.client"):
        with pytest.raises(MT5UnavailableError, match="unavailable"):
            MT5Client().connect()
    assert "MT5 last_error() failed" in caplog.text
    assert any(record.exc_info is not None for record in caplog.records)


def test_client_rejects_non_read_only_and_missing_or_failing_operations(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()
    client.connect()
    for operation in ("order_send", "shutdown", "", None):
        with pytest.raises(MT5OperationError):
            client.call(operation)
    with pytest.raises(MT5OperationError, match="unavailable"):
        client.call("copy_ticks_from")
    api.copy_rates_from = lambda: None
    with pytest.raises(MT5OperationError, match="no data"):
        client.call("copy_rates_from")
    def fail():
        raise RuntimeError("call")
    api.copy_rates_from = fail
    with pytest.raises(MT5OperationError, match="raised"):
        client.call("copy_rates_from")


def test_client_shutdown_failure_and_close_without_api(monkeypatch):
    client = MT5Client()
    client.close()
    api = FakeApi()
    install_api(monkeypatch, api)
    client.connect()
    def fail():
        raise RuntimeError("shutdown")
    api.shutdown = fail
    with pytest.raises(MT5OperationError):
        client.close()
    assert not client.connected


def test_reconnect_policy_validation_and_delay_edges():
    policy = ReconnectPolicy(4, 1, 5, 2)
    assert [policy.delay_for(i) for i in range(1, 5)] == [1, 2, 4, 5]
    single_attempt = ReconnectPolicy(1, 0, 0, 1)
    assert single_attempt.delay_for(1) == 0
    assert ReconnectPolicy(2, 0, 5, 2).delay_for(1) == 0
    assert ReconnectPolicy(2, 1, 0, 2).delay_for(1) == 0
    assert ReconnectPolicy(2, 8, 5, 2).delay_for(1) == 5
    assert ReconnectPolicy(2, 1, 5, 1).delay_for(2) == 1
    assert ReconnectPolicy(3, 1, 5, 1e308).delay_for(3) == 5
    for kwargs in ({"max_attempts": 0}, {"max_attempts": True},
                   {"initial_delay_seconds": -1}, {"max_delay_seconds": float("nan")},
                   {"initial_delay_seconds": 10**1000}, {"max_delay_seconds": 10**1000},
                   {"multiplier": 10**1000},
                   {"multiplier": 0}, {"multiplier": True}):
        with pytest.raises(ValueError):
            ReconnectPolicy(**kwargs)
    for attempt in (0, 5, True, 1.5):
        with pytest.raises(ValueError):
            policy.delay_for(attempt)


def test_symbol_discovery_mapping_and_error_translation(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()
    client.connect()
    discovery = SymbolDiscovery(client)
    metadata = discovery.discover(" EURUSD ")
    assert isinstance(metadata, SymbolMetadata)
    assert metadata.name == "EURUSD" and metadata.digits == 5
    assert metadata.trade_tick_size == 0.00001
    assert metadata.trade_contract_size == 100000
    assert metadata.currency_base == "EUR"
    assert metadata.currency_profit == "USD"
    assert metadata.currency_margin == "USD"
    assert discovery.available_symbols() == ("EURUSD", "GBPUSD")
    assert ExportedSymbolMetadata is SymbolMetadata
    with pytest.raises(ValueError):
        discovery.discover(" ")
    api.symbol = SimpleNamespace(name="EURUSD", digits=True, point=0.1)
    with pytest.raises(DataValidationError):
        discovery.discover("EURUSD")
    api.symbols = None
    with pytest.raises(MT5OperationError):
        discovery.available_symbols()


def test_symbol_discovery_optional_fields_default_to_empty_and_zero(monkeypatch):
    api = FakeApi()
    api.symbol = SimpleNamespace(name="USDJPY", digits=3, point=0.001)
    install_api(monkeypatch, api)
    client = MT5Client()
    client.connect()
    meta = SymbolDiscovery(client).discover("USDJPY")
    assert meta.trade_tick_size == 0 and meta.currency_base == ""

def test_client_reconnects_when_existing_terminal_health_check_raises(monkeypatch, caplog):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    client.connect()

    def terminal_failure():
        raise RuntimeError("terminal info failed")

    api.terminal_info = terminal_failure
    client.connect()

    health_records = [
        record for record in caplog.records
        if "health check raised during reconnect" in record.message
    ]
    assert len(health_records) == 1
    assert health_records[0].exc_info is not None
    assert api.shutdown_calls == 1
    assert len(api.initialize_calls) == 2
    assert client.connected


def test_client_health_check_exception_marks_connection_disconnected(monkeypatch):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    client.connect()

    def terminal_failure():
        raise RuntimeError("terminal info failed")

    api.terminal_info = terminal_failure
    with pytest.raises(MT5UnavailableError, match="health check failed"):
        client.require_connection()

    assert not client.connected


def test_symbol_discovery_rejects_non_iterable_symbols_result(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()
    client.connect()
    api.symbols = 7

    with pytest.raises(MT5OperationError, match="non-iterable"):
        SymbolDiscovery(client).available_symbols()

def test_client_reconnect_continues_when_stale_shutdown_raises(monkeypatch, caplog):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    client.connect()

    def terminal_failure():
        raise RuntimeError("stale terminal")

    def shutdown_failure():
        api.shutdown_calls += 1
        raise RuntimeError("shutdown failed")

    api.terminal_info = terminal_failure
    api.shutdown = shutdown_failure
    client.connect()

    assert "health check raised during reconnect" in caplog.text
    assert "shutdown failed during stale-session recovery" in caplog.text
    assert sum(record.exc_info is not None for record in caplog.records) == 2
    assert api.shutdown_calls == 1
    assert len(api.initialize_calls) == 2
    assert client.connected



def test_context_manager_does_not_suppress_body_exception(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()

    with pytest.raises(RuntimeError, match="body failure"):
        with client:
            raise RuntimeError("body failure")

    assert api.shutdown_calls == 1
    assert not client.connected


def test_context_manager_preserves_body_exception_when_shutdown_fails(
    monkeypatch,
    caplog,
):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()

    def shutdown_failure():
        api.shutdown_calls += 1
        raise RuntimeError("shutdown failure")

    api.shutdown = shutdown_failure

    with caplog.at_level("ERROR", logger="mt5.connection.client"):
        with pytest.raises(RuntimeError, match="body failure") as captured:
            with client:
                raise RuntimeError("body failure")

    assert isinstance(captured.value.__cause__, MT5OperationError)
    assert "preserving the original exception" in caplog.text
    assert any(record.exc_info is not None for record in caplog.records)
    assert api.shutdown_calls == 1
    assert not client.connected


def test_context_manager_preserves_subclass_type(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)

    class SpecializedClient(MT5Client):
        """Concrete subclass used to verify the Self return contract."""

    with SpecializedClient() as entered:
        assert isinstance(entered, SpecializedClient)

    assert api.shutdown_calls == 1


def test_context_manager_propagates_cleanup_failure_without_body_exception(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()

    def shutdown_failure():
        api.shutdown_calls += 1
        raise RuntimeError("shutdown failure")

    api.shutdown = shutdown_failure

    with pytest.raises(MT5OperationError, match="shutdown failed"):
        with client:
            assert client.connected

    assert api.shutdown_calls == 1
    assert not client.connected


def test_symbol_discovery_chains_vendor_record_access_failures(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()
    client.connect()

    class BrokenMetadata:
        @property
        def name(self):
            raise RuntimeError("vendor metadata accessor failed")

    api.symbol_info = lambda name: BrokenMetadata()
    with pytest.raises(DataValidationError, match="invalid metadata") as captured:
        SymbolDiscovery(client).discover("EURUSD")
    assert isinstance(captured.value.__cause__, RuntimeError)


def test_symbol_discovery_chains_vendor_symbol_iteration_failures(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()
    client.connect()

    class BrokenSymbols:
        def __iter__(self):
            raise RuntimeError("vendor symbol iterator failed")

    api.symbols = BrokenSymbols()
    with pytest.raises(MT5OperationError, match="opening the symbol iterator") as captured:
        SymbolDiscovery(client).available_symbols()
    assert isinstance(captured.value.__cause__, RuntimeError)


def test_client_retries_pending_shutdown_before_reinitialization(monkeypatch, caplog):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    client.connect()
    original_shutdown = api.shutdown

    def shutdown_failure():
        api.shutdown_calls += 1
        raise RuntimeError("temporary shutdown failure")

    api.shutdown = shutdown_failure
    with pytest.raises(MT5OperationError, match="shutdown failed"):
        client.close()
    assert not client.connected

    api.shutdown = original_shutdown
    with caplog.at_level("WARNING", logger="mt5.connection.client"):
        client.connect()

    assert api.shutdown_calls == 2
    assert len(api.initialize_calls) == 2
    assert client.connected


def test_client_stale_shutdown_failure_remains_retryable_after_health_check_failure(
    monkeypatch,
):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    client.connect()
    original_shutdown = api.shutdown
    original_terminal_info = api.terminal_info
    def terminal_failure():
        raise RuntimeError("stale terminal health check")
    def shutdown_failure():
        api.shutdown_calls += 1
        raise RuntimeError("stale shutdown failure")
    api.terminal_info = terminal_failure
    api.shutdown = shutdown_failure
    client.connect()
    assert client.connected
    with pytest.raises(MT5UnavailableError):
        client.require_connection()
    api.shutdown = original_shutdown
    api.terminal_info = original_terminal_info
    shutdowns_before_retry = api.shutdown_calls
    initializations_before_retry = len(api.initialize_calls)
    client.connect()
    assert api.shutdown_calls == shutdowns_before_retry + 1
    assert len(api.initialize_calls) == initializations_before_retry + 1
    assert client.connected
    api.terminal = None
    with pytest.raises(MT5UnavailableError):
        client.require_connection()
    api.terminal = SimpleNamespace(name="Terminal", build=5000)
    shutdowns_after_successful_retry = api.shutdown_calls
    client.connect()
    assert api.shutdown_calls == shutdowns_after_successful_retry + 1
    assert client.connected


def test_client_pending_shutdown_retry_logs_message_and_exception(
    monkeypatch,
    caplog,
):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    client.connect()
    def shutdown_failure():
        api.shutdown_calls += 1
        raise RuntimeError("pending shutdown retry failed")
    api.shutdown = shutdown_failure
    with pytest.raises(MT5OperationError, match="shutdown failed"):
        client.close()
    with caplog.at_level("WARNING", logger="mt5.connection.client"):
        client.connect()
    retry_records = [
        record for record in caplog.records
        if "MT5 shutdown retry failed before initialization" in record.message
    ]
    assert len(retry_records) == 1
    assert retry_records[0].exc_info is not None
    assert client.connected


def test_client_marks_shutdown_pending_after_health_check_failure(monkeypatch):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)
    client.connect()
    api.terminal = None

    with pytest.raises(MT5UnavailableError, match="unavailable"):
        client.require_connection()

    api.terminal = SimpleNamespace(name="Terminal", build=5000)
    client.connect()
    assert api.shutdown_calls == 1
    assert len(api.initialize_calls) == 2
    assert client.connected


def test_symbol_discovery_classifies_record_type_errors_separately(monkeypatch):
    api = FakeApi()
    install_api(monkeypatch, api)
    client = MT5Client()
    client.connect()

    class BrokenSymbolRecord:
        @property
        def name(self):
            raise TypeError("vendor symbol field failed")

    api.symbols = [BrokenSymbolRecord()]
    with pytest.raises(MT5OperationError, match="failed while reading") as captured:
        SymbolDiscovery(client).available_symbols()
    assert isinstance(captured.value.__cause__, TypeError)


@pytest.mark.parametrize("failure_mode", ["false", "exception"])
def test_client_retries_shutdown_after_initialization_failure(
    monkeypatch,
    failure_mode,
):
    api = FakeApi()
    client = MT5Client()
    install_api(monkeypatch, api)

    if failure_mode == "false":
        api.initialized = False
        with pytest.raises(MT5UnavailableError, match="initialize failed"):
            client.connect()
    else:
        def initialize_failure(**kwargs):
            api.initialize_calls.append(kwargs)
            raise RuntimeError("initialization transport failure")

        api.initialize = initialize_failure
        with pytest.raises(MT5UnavailableError, match="initialization raised"):
            client.connect()

    assert not client.connected
    api.initialized = True
    api.initialize = lambda **kwargs: (
        api.initialize_calls.append(kwargs) or True
    )

    client.connect()

    assert api.shutdown_calls == 1
    assert len(api.initialize_calls) == 2
    assert client.connected
