"""MT5 terminal connection package.

Responsibility: expose the terminal client and reconnect policy.
Version: v1.00
Python: 3.13.17+
"""
from mt5.connection.client import MT5Client
from mt5.connection.reconnect import ReconnectPolicy

__all__ = ["MT5Client", "ReconnectPolicy"]
