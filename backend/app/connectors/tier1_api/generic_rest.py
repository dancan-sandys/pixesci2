"""Generic REST connector — Tier 1.

Allows any HTTP REST endpoint to be called as a workflow step.
Useful for custom LIMS, internal APIs, or webhooks.
"""

from __future__ import annotations

from typing import Any

import httpx
from loguru import logger


class GenericRESTConnector:
    name = "generic_rest"
    tier = 1

    async def is_available(self) -> bool:
        return True  # always available — just needs a URL

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        url = config.get("url") or inputs.get("url")
        if not url:
            raise ValueError("generic_rest connector requires 'url' in config")

        method = config.get("method", "GET").upper()
        headers = {**config.get("headers", {}), **inputs.get("headers", {})}
        params = {**config.get("params", {}), **inputs.get("params", {})}
        body = inputs.get("body") or config.get("body")
        auth_type = config.get("auth_type")
        timeout = config.get("timeout", 60)

        if auth_type == "bearer":
            headers["Authorization"] = f"Bearer {config['token']}"
        elif auth_type == "api_key":
            key_header = config.get("api_key_header", "X-API-Key")
            headers[key_header] = config["api_key"]
        elif auth_type == "basic":
            import base64
            creds = base64.b64encode(f"{config['username']}:{config['password']}".encode()).decode()
            headers["Authorization"] = f"Basic {creds}"

        logger.info(f"generic_rest: {method} {url}")

        async with httpx.AsyncClient(timeout=timeout) as client:
            request_kwargs: dict[str, Any] = {"headers": headers, "params": params}
            if body is not None:
                if isinstance(body, dict):
                    request_kwargs["json"] = body
                else:
                    request_kwargs["content"] = str(body).encode()

            r = await client.request(method, url, **request_kwargs)

        try:
            response_data = r.json()
        except Exception:
            response_data = r.text

        result = {
            "status_code": r.status_code,
            "response": response_data,
            "headers": dict(r.headers),
            "artifacts": [],
        }

        if not config.get("allow_error", False):
            r.raise_for_status()

        return result
