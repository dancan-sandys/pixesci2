"""Immutable hash-chained audit logger.

Every event appended to the log is hashed as:
    SHA-256( prev_hash + timestamp_iso + actor + event_type + details_json )

The chain can be re-walked to detect any tampering.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditEntry


async def _get_prev_hash(db: AsyncSession, execution_id: str | None) -> str:
    from sqlalchemy import select, desc

    stmt = (
        select(AuditEntry.entry_hash)
        .where(AuditEntry.execution_id == execution_id)
        .order_by(desc(AuditEntry.timestamp))
        .limit(1)
    )
    result = await db.execute(stmt)
    row = result.scalar_one_or_none()
    return row if row is not None else "0" * 64


def _compute_hash(prev_hash: str, timestamp: str, actor: str, event_type: str, details_json: str) -> str:
    payload = f"{prev_hash}{timestamp}{actor}{event_type}{details_json}"
    return hashlib.sha256(payload.encode()).hexdigest()


async def log_event(
    db: AsyncSession,
    *,
    event_type: str,
    details: dict[str, Any],
    execution_id: str | None = None,
    step_execution_id: str | None = None,
    actor: str = "system",
) -> AuditEntry:
    now = datetime.utcnow()  # naive UTC — matches what SQLite returns on query
    timestamp_iso = now.isoformat()
    details_json = json.dumps(details, default=str, sort_keys=True)
    prev_hash = await _get_prev_hash(db, execution_id)
    entry_hash = _compute_hash(prev_hash, timestamp_iso, actor, event_type, details_json)

    entry = AuditEntry(
        execution_id=execution_id,
        step_execution_id=step_execution_id,
        event_type=event_type,
        timestamp=now,
        actor=actor,
        details_json=details_json,
        prev_hash=prev_hash,
        entry_hash=entry_hash,
    )
    db.add(entry)
    await db.flush()
    return entry


async def verify_chain(db: AsyncSession, execution_id: str) -> list[str]:
    """Re-walk the audit chain for an execution; return list of tampering errors."""
    from sqlalchemy import select, asc

    stmt = (
        select(AuditEntry)
        .where(AuditEntry.execution_id == execution_id)
        .order_by(asc(AuditEntry.timestamp))
    )
    result = await db.execute(stmt)
    entries = result.scalars().all()

    errors: list[str] = []
    prev_hash = "0" * 64
    for entry in entries:
        expected = _compute_hash(
            prev_hash,
            entry.timestamp.isoformat(),
            entry.actor,
            entry.event_type,
            entry.details_json,
        )
        if expected != entry.entry_hash:
            errors.append(f"Hash mismatch on audit entry {entry.id} (event={entry.event_type})")
        prev_hash = entry.entry_hash
    return errors
