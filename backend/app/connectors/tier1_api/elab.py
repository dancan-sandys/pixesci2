"""eLABftw connector — Tier 1 REST API.

eLABftw is a free, open-source ELN (self-hosted). Prioritized over Benchling
for internal development and testing.

API docs: https://doc.elabftw.net/api/v2/
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
from loguru import logger

from app.config import settings


class ElabFTWConnector:
    name = "elabftw"
    tier = 1

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=settings.ELABFTW_HOST.rstrip("/") + "/api/v2",
            headers={
                "Authorization": settings.ELABFTW_API_KEY,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=30,
        )

    async def is_available(self) -> bool:
        if not settings.ELABFTW_API_KEY:
            return False
        try:
            async with self._client() as c:
                r = await c.get("/users/me")
                return r.status_code == 200
        except Exception:
            return False

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        action = config.get("action", "get_experiment")

        async with self._client() as client:
            if action == "get_experiment":
                return await self._get_experiment(client, config, inputs)
            elif action == "create_experiment":
                return await self._create_experiment(client, config, inputs)
            elif action == "upload_file":
                return await self._upload_file(client, config, inputs)
            elif action == "add_comment":
                return await self._add_comment(client, config, inputs)
            else:
                raise ValueError(f"Unknown eLABftw action: '{action}'")

    async def _get_experiment(self, client: httpx.AsyncClient, config: dict, inputs: dict) -> dict:
        exp_id = config.get("experiment_id") or inputs.get("experiment_id")
        if not exp_id:
            raise ValueError("eLABftw get_experiment requires 'experiment_id'")
        r = await client.get(f"/experiments/{exp_id}")
        r.raise_for_status()
        data = r.json()
        return {
            "experiment_id": exp_id,
            "title": data.get("title", ""),
            "body": data.get("body", ""),
            "status": data.get("status", ""),
            "created_at": data.get("created_at", ""),
            "raw": data,
        }

    async def _create_experiment(self, client: httpx.AsyncClient, config: dict, inputs: dict) -> dict:
        title = config.get("title") or inputs.get("title", "PixeSci Experiment")
        body = config.get("body") or inputs.get("body", "")
        category_id = config.get("category_id", 1)

        r = await client.post("/experiments", json={"title": title, "body": body, "category": category_id})
        r.raise_for_status()
        location = r.headers.get("Location", "")
        exp_id = location.split("/")[-1]
        logger.info(f"eLABftw: created experiment {exp_id}")
        return {"experiment_id": exp_id, "title": title, "location": location}

    async def _upload_file(self, client: httpx.AsyncClient, config: dict, inputs: dict) -> dict:
        exp_id = config.get("experiment_id") or inputs.get("experiment_id")
        file_path = Path(inputs.get("file_path", ""))
        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")
        comment = config.get("comment", "Uploaded by PixeSci")

        with file_path.open("rb") as fh:
            r = await client.post(
                f"/experiments/{exp_id}/uploads",
                files={"file": (file_path.name, fh)},
                data={"comment": comment},
            )
        r.raise_for_status()
        return {"uploaded": file_path.name, "experiment_id": exp_id}

    async def _add_comment(self, client: httpx.AsyncClient, config: dict, inputs: dict) -> dict:
        exp_id = config.get("experiment_id") or inputs.get("experiment_id")
        comment = config.get("comment") or inputs.get("comment", "")
        r = await client.post(f"/experiments/{exp_id}/comments", json={"comment": comment})
        r.raise_for_status()
        return {"experiment_id": exp_id, "comment_added": True}
