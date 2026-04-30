"""Connector registry — maps tool names to connector instances."""

from __future__ import annotations

from app.connectors.base import Connector

_registry: dict[str, Connector] = {}


def register(connector: Connector) -> None:
    _registry[connector.name] = connector


def get_connector(name: str) -> Connector:
    if name not in _registry:
        raise ValueError(f"No connector registered for tool '{name}'. Available: {list(_registry)}")
    return _registry[name]


def list_connectors() -> list[dict]:
    return [{"name": c.name, "tier": c.tier} for c in _registry.values()]
