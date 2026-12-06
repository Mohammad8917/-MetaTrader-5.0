"""Read-only adapter over the official MetaTrader5 Python package.

Responsibility: own MT5 terminal initialization, connection checks, read-only calls,
and shutdown. Trading and external market-data access are deliberately unsupported.
Version: v1.00
Python: 3.13.17+
"""

from __future__ import annotations

import importlib
import logging
from threading import RLock
from types import ModuleType, TracebackType
from typing import Any, Literal, Self

from core.errors import MT5OperationError, MT5UnavailableError


_LOGGER = logging.getLogger(__name__)


class MT5Client:
    """Thread-safe lifecycle wrapper for the official MetaTrader5 package."""

    _READ_ONLY_OPERATIONS = frozenset({
        "terminal_info",
        "symbol_info",
        "symbols_get",
        "symbol_info_tick",
        "copy_rates_from",
        "copy_rates_from_pos",
        "copy_rates_range",
        "copy_ticks_from",
        "copy_ticks_range",
    })

    def __init__(self, *, terminal_path: str | None = None) -> None:
        invalid_path = (
            terminal_path is not None
            and (not isinstance(terminal_path, str) or not terminal_path.strip())
        )
        if invalid_path:
            raise ValueError("terminal_path must be a non-empty string when provided")
        self._terminal_path = terminal_path
        self._api: ModuleType | None = None
        self._connected = False
        self._shutdown_pending = False
        self._lock = RLock()

    def _load_api(self) -> ModuleType:
        if self._api is None:
            try:
                self._api = importlib.import_module("MetaTrader5")
            except ImportError as exc:
                raise MT5UnavailableError(
                    "The official MetaTrader5 Python package is not installed"
                ) from exc
        return self._api

    @staticmethod
    def _last_error(api: ModuleType) -> str:
        try:
            return repr(api.last_error())
        except Exception:
            _LOGGER.warning(
                "MT5 last_error() failed; using the diagnostic fallback",
                exc_info=True,
            )
            return "MT5 last_error() was unavailable"

    @property
    def connected(self) -> bool:
        with self._lock:
            return self._connected

    def connect(self) -> None:
        """Initialize MT5, recovering a stale connection when necessary.

        The official MT5 adapter is an external extension boundary. During
        stale-session recovery, failures from terminal_info() or shutdown()
        are recorded and recovery continues to initialize a fresh session.
        """
        with self._lock:
            api = self._load_api()
            if self._shutdown_pending and not self._connected:
                try:
                    api.shutdown()
                except Exception:
                    _LOGGER.warning(
                        "MT5 shutdown retry failed before initialization; "
                        "continuing with reinitialization",
                        exc_info=True,
                    )
                else:
                    self._shutdown_pending = False

            if self._connected:
                try:
                    if api.terminal_info() is not None:
                        return
                except Exception:
                    _LOGGER.warning(
                        "MT5 terminal health check raised during reconnect; "
                        "attempting stale-session recovery",
                        exc_info=True,
                    )
                self._connected = False
                try:
                    api.shutdown()
                except Exception:
                    self._shutdown_pending = True
                    _LOGGER.warning(
                        "MT5 shutdown failed during stale-session recovery; "
                        "continuing with reinitialization",
                        exc_info=True,
                    )
                else:
                    self._shutdown_pending = False

            kwargs: dict[str, Any] = {}
            if self._terminal_path:
                kwargs["path"] = self._terminal_path
            try:
                initialized = api.initialize(**kwargs)
            except Exception as exc:
                self._connected = False
                self._shutdown_pending = True
                raise MT5UnavailableError(
                    "MT5 initialization raised an exception"
                ) from exc
            if not initialized:
                self._connected = False
                self._shutdown_pending = True
                raise MT5UnavailableError(
                    f"MT5 initialize failed: {self._last_error(api)}"
                )
            self._connected = True

    def require_connection(self) -> ModuleType:
        with self._lock:
            if not self._connected:
                raise MT5UnavailableError("MT5 terminal is not connected")
            api = self._load_api()
            try:
                terminal = api.terminal_info()
            except Exception as exc:
                self._connected = False
                self._shutdown_pending = True
                raise MT5UnavailableError("MT5 terminal health check failed") from exc
            if terminal is None:
                self._connected = False
                self._shutdown_pending = True
                raise MT5UnavailableError(
                    f"MT5 terminal is unavailable: {self._last_error(api)}"
                )
            return api

    def call(self, operation: str, *args: Any, **kwargs: Any) -> Any:
        if (
            not isinstance(operation, str)
            or operation not in self._READ_ONLY_OPERATIONS
        ):
            raise MT5OperationError(
                f"Unsupported or non-read-only MT5 operation: {operation!r}"
            )
        with self._lock:
            api = self.require_connection()
            method = getattr(api, operation, None)
            if not callable(method):
                raise MT5OperationError(f"MT5 operation is unavailable: {operation}")
            try:
                result = method(*args, **kwargs)
            except Exception as exc:
                raise MT5OperationError(
                    f"MT5 operation {operation!r} raised an exception"
                ) from exc
            if result is None:
                raise MT5OperationError(
                    f"MT5 operation {operation!r} returned no data: "
                    f"{self._last_error(api)}"
                )
            return result

    def close(self) -> None:
        with self._lock:
            api = self._api
            should_shutdown = self._connected or self._shutdown_pending
            self._connected = False
            if api is not None and should_shutdown:
                try:
                    api.shutdown()
                except Exception as exc:
                    self._shutdown_pending = True
                    raise MT5OperationError("MT5 terminal shutdown failed") from exc
                else:
                    self._shutdown_pending = False

    def __enter__(self) -> Self:
        self.connect()
        return self

    def __exit__(
        self,
        _exc_type: type[BaseException] | None,
        exc: BaseException | None,
        _traceback: TracebackType | None,
    ) -> Literal[False]:
        try:
            self.close()
        except MT5OperationError as cleanup_error:
            if exc is None:
                raise
            _LOGGER.error(
                "MT5 shutdown failed while leaving a context with an active exception; "
                "preserving the original exception",
                exc_info=(
                    type(cleanup_error),
                    cleanup_error,
                    cleanup_error.__traceback__,
                ),
            )
            raise exc from cleanup_error
        return False
