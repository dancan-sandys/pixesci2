"""Base connector interface — every connector implements this Protocol."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class Connector(Protocol):
    name: str
    tier: int  # 1=API, 2=CLI, 3=scripting, 4=RPA

    async def is_available(self) -> bool:
        """Return True if the tool is installed and reachable."""
        ...

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        """Execute the connector action and return outputs dict."""
        ...
