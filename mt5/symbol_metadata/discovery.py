"""Symbol discovery through the connected MT5 terminal.

Responsibility: query MT5 symbol records and map them to canonical metadata contracts.
Version: v1.00
Python: 3.13.17+
"""
from __future__ import annotations

from core.contracts import SymbolMetadata
from core.errors import DataValidationError, MT5OperationError
from mt5.connection.client import MT5Client


class SymbolDiscovery:
    def __init__(self, client: MT5Client) -> None:
        self._client = client

    def discover(self, name: str) -> SymbolMetadata:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Symbol name cannot be empty")
        requested_name = name.strip()
        raw = self._client.call("symbol_info", requested_name)
        try:
            return SymbolMetadata(
                name=raw.name,
                digits=raw.digits,
                point=raw.point,
                trade_tick_size=getattr(raw, "trade_tick_size", 0.0) or 0.0,
                trade_contract_size=getattr(raw, "trade_contract_size", 0.0) or 0.0,
                currency_base=getattr(raw, "currency_base", "") or "",
                currency_profit=getattr(raw, "currency_profit", "") or "",
                currency_margin=getattr(raw, "currency_margin", "") or "",
            )
        except (
            AttributeError,
            OverflowError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
        ) as exc:
            raise DataValidationError(
                f"MT5 returned invalid metadata for symbol {requested_name!r}"
            ) from exc

    def available_symbols(self) -> tuple[str, ...]:
        records = self._client.call("symbols_get")
        try:
            iterator = iter(records)
        except TypeError as exc:
            raise MT5OperationError(
                "MT5 symbols_get returned a non-iterable result"
            ) from exc
        except (OverflowError, OSError, RuntimeError, ValueError) as exc:
            raise MT5OperationError(
                "MT5 symbols_get failed while opening the symbol iterator"
            ) from exc

        try:
            names = {
                name
                for record in iterator
                if isinstance((name := getattr(record, "name", None)), str) and name
            }
        except (OverflowError, OSError, RuntimeError, TypeError, ValueError) as exc:
            raise MT5OperationError(
                "MT5 symbols_get failed while reading symbol records"
            ) from exc
        return tuple(sorted(names))
