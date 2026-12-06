"""Batch 01 tests for the read-only MT5 terminal probe CLI."""

import runpy
import sys
from types import SimpleNamespace
from typing import ClassVar

import pytest

from core.errors import MT5OperationError, MT5UnavailableError
from scripts import probe_mt5


class FakeClient:
    instances: ClassVar[list["FakeClient"]] = []
    def __init__(self, *, terminal_path=None):
        self.terminal_path = terminal_path
        self.closed = False
        self.instances.append(self)
    def connect(self):
        return None
    def call(self, operation):
        assert operation == "terminal_info"
        return SimpleNamespace(name="Test Terminal", build=5001)
    def close(self):
        self.closed = True


def test_probe_success_prints_terminal_details(monkeypatch, capsys):
    FakeClient.instances.clear()
    monkeypatch.setattr(probe_mt5, "MT5Client", FakeClient)
    assert probe_mt5.main(["--terminal-path", "C:/mt5.exe"]) == 0
    out = capsys.readouterr()
    assert "MT5 connected" in out.out
    assert "Test Terminal" in out.out and "5001" in out.out
    assert FakeClient.instances[-1].terminal_path == "C:/mt5.exe"
    assert FakeClient.instances[-1].closed


def test_probe_connection_error_returns_two_and_closes(monkeypatch, capsys):
    class Broken(FakeClient):
        def connect(self):
            raise MT5UnavailableError("offline")
    monkeypatch.setattr(probe_mt5, "MT5Client", Broken)
    assert probe_mt5.main([]) == 2
    out = capsys.readouterr()
    assert "MT5 unavailable: offline" in out.err
    assert Broken.instances[-1].closed


def test_probe_shutdown_error_returns_two(monkeypatch, capsys):
    class BrokenClose(FakeClient):
        def close(self):
            raise MT5OperationError("shutdown failed")
    monkeypatch.setattr(probe_mt5, "MT5Client", BrokenClose)
    assert probe_mt5.main([]) == 2
    out = capsys.readouterr()
    assert "MT5 shutdown error" in out.err


def test_probe_missing_terminal_info_attributes_use_unknown(monkeypatch, capsys):
    class Sparse(FakeClient):
        def call(self, operation):
            return object()
    monkeypatch.setattr(probe_mt5, "MT5Client", Sparse)
    assert probe_mt5.main([]) == 0
    assert "terminal=unknown" in capsys.readouterr().out

def test_probe_module_entry_point_exits_successfully(monkeypatch, capsys):
    api = SimpleNamespace(
        initialize=lambda **kwargs: True,
        terminal_info=lambda: SimpleNamespace(name="Entry Terminal", build=6001),
        shutdown=lambda: None,
    )
    monkeypatch.setitem(sys.modules, "MetaTrader5", api)
    monkeypatch.setattr(sys, "argv", ["probe_mt5"])
    monkeypatch.delitem(sys.modules, "scripts.probe_mt5", raising=False)

    with pytest.raises(SystemExit) as raised:
        runpy.run_module("scripts.probe_mt5", run_name="__main__", alter_sys=True)

    assert raised.value.code == 0
    assert "Entry Terminal" in capsys.readouterr().out

