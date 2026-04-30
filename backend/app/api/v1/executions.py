from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import verify_chain
from app.core.orchestrator import execute_workflow
from app.db.session import get_db
from app.models.execution import Execution
from app.models.step import StepExecution
from app.models.workflow import Workflow

router = APIRouter(prefix="/executions", tags=["executions"])


class TriggerRequest(BaseModel):
    workflow_id: str
    operator: str = ""
    trigger_data: dict = {}


def _exec_response(ex: Execution) -> dict:
    return {
        "id": ex.id,
        "workflow_id": ex.workflow_id,
        "status": ex.status,
        "triggered_by": ex.triggered_by,
        "operator": ex.operator,
        "started_at": ex.started_at.isoformat() if ex.started_at else None,
        "completed_at": ex.completed_at.isoformat() if ex.completed_at else None,
        "created_at": ex.created_at.isoformat(),
    }


@router.post("")
async def trigger_execution(body: TriggerRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Workflow).where(Workflow.id == body.workflow_id))
    wf = result.scalar_one_or_none()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")

    execution = await execute_workflow(
        db,
        workflow=wf,
        triggered_by="manual",
        operator=body.operator,
        trigger_data=body.trigger_data,
    )
    return {"data": _exec_response(execution), "error": None, "meta": {}}


@router.get("")
async def list_executions(workflow_id: str | None = None, db: AsyncSession = Depends(get_db)):
    stmt = select(Execution).order_by(Execution.created_at.desc())
    if workflow_id:
        stmt = stmt.where(Execution.workflow_id == workflow_id)
    result = await db.execute(stmt)
    executions = result.scalars().all()
    return {"data": [_exec_response(e) for e in executions], "error": None, "meta": {"count": len(executions)}}


@router.get("/{execution_id}")
async def get_execution(execution_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Execution).where(Execution.id == execution_id))
    ex = result.scalar_one_or_none()
    if not ex:
        raise HTTPException(status_code=404, detail="Execution not found")
    return {"data": _exec_response(ex), "error": None, "meta": {}}


@router.get("/{execution_id}/steps")
async def get_execution_steps(execution_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(StepExecution)
        .where(StepExecution.execution_id == execution_id)
        .order_by(StepExecution.created_at)
    )
    steps = result.scalars().all()
    return {
        "data": [
            {
                "id": s.id,
                "step_name": s.step_name,
                "connector_name": s.connector_name,
                "tier": s.tier,
                "status": s.status,
                "error": s.error,
                "started_at": s.started_at.isoformat() if s.started_at else None,
                "completed_at": s.completed_at.isoformat() if s.completed_at else None,
            }
            for s in steps
        ],
        "error": None,
        "meta": {},
    }


@router.get("/{execution_id}/audit")
async def get_audit_trail(execution_id: str, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import asc
    from app.models.audit import AuditEntry

    result = await db.execute(
        select(AuditEntry)
        .where(AuditEntry.execution_id == execution_id)
        .order_by(asc(AuditEntry.timestamp))
    )
    entries = result.scalars().all()
    integrity_errors = await verify_chain(db, execution_id)
    return {
        "data": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "timestamp": e.timestamp.isoformat(),
                "actor": e.actor,
                "entry_hash": e.entry_hash,
            }
            for e in entries
        ],
        "error": None,
        "meta": {"integrity_ok": len(integrity_errors) == 0, "integrity_errors": integrity_errors},
    }
