"""Immutable internal event envelope.

Responsibility: validate and represent internal application events only.
Version: v1.00
Python: 3.13.17+
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any
from uuid import uuid4


def _freeze(value: Any) -> Any:
    """Recursively freeze built-in container values used in event payloads."""
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(_freeze(item) for item in value)
    return value


def _normalize_utc(value: datetime) -> datetime:
    try:
        offset = value.utcoffset()
    except (OverflowError, OSError, TypeError, ValueError) as exc:
        raise ValueError("occurred_at has an invalid timezone offset") from exc
    if value.tzinfo is None or offset is None:
        raise ValueError("occurred_at must be timezone-aware")
    try:
        return value.astimezone(UTC)
    except (OverflowError, OSError, TypeError, ValueError) as exc:
        raise ValueError("occurred_at cannot be represented in UTC") from exc


@dataclass(frozen=True, slots=True)
class DomainEvent:
    event_type: str
    payload: Mapping[str, Any] = field(default_factory=dict)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    event_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if not isinstance(self.event_type, str) or not self.event_type.strip():
            raise ValueError("event_type cannot be empty")
        if not isinstance(self.event_id, str) or not self.event_id.strip():
            raise ValueError("event_id cannot be empty")
        if not isinstance(self.payload, Mapping):
            raise ValueError("payload must be a mapping")
        if not isinstance(self.occurred_at, datetime):
            raise ValueError("occurred_at must be a datetime")
        occurred_at = _normalize_utc(self.occurred_at)
        object.__setattr__(self, "event_type", self.event_type.strip())
        object.__setattr__(self, "event_id", self.event_id.strip())
        object.__setattr__(self, "payload", _freeze(self.payload))
        object.__setattr__(self, "occurred_at", occurred_at)
