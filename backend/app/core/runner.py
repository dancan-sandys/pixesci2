"""Step runner — executes a single workflow step via the appropriate connector tier."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import log_event
from app.models.step import StepExecution


async def run_step(
    db: AsyncSession,
    *,
    execution_id: str,
    step_def: dict[str, Any],
    resolved_inputs: dict[str, Any],
) -> StepExecution:
    """Execute a single step and return the completed StepExecution record."""
    from app.connectors.registry import get_connector

    step = StepExecution(
        execution_id=execution_id,
        step_name=step_def.get("name", step_def["id"]),
        connector_name=step_def["connector"],
        tier=step_def.get("tier", 1),
        status="running",
        inputs_json=json.dumps(resolved_inputs, default=str),
        started_at=datetime.utcnow(),
    )
    db.add(step)
    await db.flush()

    await log_event(
        db,
        event_type="step_started",
        details={"step_id": step_def["id"], "connector": step_def["connector"], "inputs": resolved_inputs},
        execution_id=execution_id,
        step_execution_id=step.id,
    )

    try:
        connector = get_connector(step_def["connector"])
        outputs = await connector.run(config=step_def.get("config", {}), inputs=resolved_inputs)
        step.status = "success"
        step.outputs_json = json.dumps(outputs, default=str)
        step.artifacts_json = json.dumps(outputs.get("artifacts", []), default=str)
    except Exception as exc:
        logger.exception(f"Step '{step_def['id']}' failed: {exc}")
        step.status = "failed"
        step.error = str(exc)
        await log_event(
            db,
            event_type="step_failed",
            details={"step_id": step_def["id"], "error": str(exc)},
            execution_id=execution_id,
            step_execution_id=step.id,
        )
        raise

    step.completed_at = datetime.utcnow()
    await log_event(
        db,
        event_type="step_completed",
        details={"step_id": step_def["id"], "outputs": json.loads(step.outputs_json)},
        execution_id=execution_id,
        step_execution_id=step.id,
    )
    return step
