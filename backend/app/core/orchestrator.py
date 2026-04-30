"""Workflow orchestrator — drives execution of a complete workflow."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

import yaml
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import log_event
from app.core.runner import run_step
from app.models.execution import Execution
from app.models.workflow import Workflow


def _resolve_inputs(step_def: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Replace $steps.{id}.{key} references with values from execution context."""
    raw_inputs: dict[str, Any] = step_def.get("inputs", {})
    resolved: dict[str, Any] = {}
    for k, v in raw_inputs.items():
        if isinstance(v, str) and v.startswith("$steps."):
            # format: $steps.<step_id>.<output_key>
            parts = v.lstrip("$").split(".")
            if len(parts) == 3:
                _, step_id, output_key = parts
                resolved[k] = context.get("steps", {}).get(step_id, {}).get(output_key)
            else:
                resolved[k] = v
        elif isinstance(v, str) and v.startswith("$trigger."):
            key = v[len("$trigger."):]
            resolved[k] = context.get("trigger", {}).get(key)
        else:
            resolved[k] = v
    return resolved


async def execute_workflow(
    db: AsyncSession,
    *,
    workflow: Workflow,
    triggered_by: str = "manual",
    operator: str = "",
    trigger_data: dict[str, Any] | None = None,
) -> Execution:
    execution = Execution(
        workflow_id=workflow.id,
        triggered_by=triggered_by,
        operator=operator,
        status="running",
        started_at=datetime.utcnow(),
    )
    db.add(execution)
    await db.flush()

    await log_event(
        db,
        event_type="execution_started",
        details={"workflow": workflow.name, "version": workflow.version, "trigger": triggered_by},
        execution_id=execution.id,
        actor=operator or "system",
    )

    wf_def: dict[str, Any] = yaml.safe_load(workflow.yaml_definition)
    steps: list[dict[str, Any]] = wf_def.get("steps", [])

    context: dict[str, Any] = {"trigger": trigger_data or {}, "steps": {}}
    failed = False

    for step_def in steps:
        step_id = step_def["id"]
        on_failure = step_def.get("on_failure", "stop")
        retry_cfg = step_def.get("retry", {})
        max_attempts = retry_cfg.get("count", 0) + 1
        delay_s = retry_cfg.get("delay_seconds", 5)

        resolved_inputs = _resolve_inputs(step_def, context)

        last_exc: Exception | None = None
        for attempt in range(max_attempts):
            try:
                step_exec = await run_step(
                    db,
                    execution_id=execution.id,
                    step_def=step_def,
                    resolved_inputs=resolved_inputs,
                )
                context["steps"][step_id] = json.loads(step_exec.outputs_json)
                last_exc = None
                break
            except Exception as exc:
                last_exc = exc
                if attempt < max_attempts - 1:
                    import asyncio
                    logger.warning(f"Step '{step_id}' attempt {attempt + 1} failed, retrying in {delay_s}s")
                    await asyncio.sleep(delay_s)

        if last_exc is not None:
            if on_failure == "stop":
                failed = True
                break
            elif on_failure == "continue":
                context["steps"][step_id] = {}
                logger.warning(f"Step '{step_id}' failed but on_failure=continue — proceeding")

    execution.status = "failed" if failed else "success"
    execution.completed_at = datetime.utcnow()

    await log_event(
        db,
        event_type="execution_completed",
        details={"status": execution.status},
        execution_id=execution.id,
        actor=operator or "system",
    )

    return execution
