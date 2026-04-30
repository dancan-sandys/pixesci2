import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class AuditEntry(Base):
    """Immutable hash-chained audit log entry.

    Each entry's entry_hash is SHA-256(prev_hash + timestamp + actor + event_type + details_json).
    Tamper detection: re-compute the chain and compare.
    """

    __tablename__ = "audit_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    execution_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("executions.id"), nullable=True, index=True)
    step_execution_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("step_executions.id"), nullable=True)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now(), index=True)
    actor: Mapped[str] = mapped_column(String(255), nullable=False, default="system")
    details_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    prev_hash: Mapped[str] = mapped_column(String(64), nullable=False, default="0" * 64)
    entry_hash: Mapped[str] = mapped_column(String(64), nullable=False)
