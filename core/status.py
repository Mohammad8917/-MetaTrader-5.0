"""Shared lifecycle status definitions.

Responsibility: provide stable status values without performing state transitions.
Version: v1.00
Python: 3.13.17+
"""
from enum import StrEnum


class ComponentStatus(StrEnum):
    INITIALIZING = "initializing"
    READY = "ready"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"
    STOPPED = "stopped"
