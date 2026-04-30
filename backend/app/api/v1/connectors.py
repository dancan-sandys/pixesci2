from __future__ import annotations

from fastapi import APIRouter

from app.connectors.registry import list_connectors

router = APIRouter(prefix="/connectors", tags=["connectors"])


@router.get("")
async def list_registered_connectors():
    connectors = list_connectors()
    return {"data": connectors, "error": None, "meta": {"count": len(connectors)}}
