"""Broker symbol metadata package.

Responsibility: expose symbol metadata models and discovery adapter.
Version: v1.00
Python: 3.13.17+
"""
from mt5.symbol_metadata.discovery import SymbolDiscovery
from mt5.symbol_metadata.models import SymbolMetadata

__all__ = ["SymbolMetadata", "SymbolDiscovery"]
