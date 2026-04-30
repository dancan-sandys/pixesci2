from __future__ import annotations

import yaml
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.schema_validator import validate_workflow
from app.db.session import get_db
from app.models.workflow import Workflow

router = APIRouter(prefix="/workflows", tags=["workflows"])


class WorkflowCreate(BaseModel):
    name: str
    description: str = ""
    yaml_definition: str
    version: str = "1.0.0"
    is_template: bool = False


class WorkflowResponse(BaseModel):
    id: str
    name: str
    description: str
    version: str
    is_template: bool
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


def _to_response(wf: Workflow) -> dict:
    return {
        "id": wf.id,
        "name": wf.name,
        "description": wf.description,
        "version": wf.version,
        "is_template": wf.is_template,
        "created_at": wf.created_at.isoformat(),
        "updated_at": wf.updated_at.isoformat(),
    }


@router.get("")
async def list_workflows(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Workflow).order_by(Workflow.created_at.desc()))
    workflows = result.scalars().all()
    return {"data": [_to_response(w) for w in workflows], "error": None, "meta": {"count": len(workflows)}}


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_workflow(body: WorkflowCreate, db: AsyncSession = Depends(get_db)):
    try:
        parsed = yaml.safe_load(body.yaml_definition)
    except yaml.YAMLError as exc:
        raise HTTPException(status_code=422, detail=f"Invalid YAML: {exc}")

    errors = validate_workflow(parsed)
    if errors:
        raise HTTPException(status_code=422, detail={"validation_errors": errors})

    wf = Workflow(
        name=body.name,
        description=body.description,
        yaml_definition=body.yaml_definition,
        version=body.version,
        is_template=body.is_template,
    )
    db.add(wf)
    await db.flush()
    return {"data": _to_response(wf), "error": None, "meta": {}}


@router.get("/{workflow_id}")
async def get_workflow(workflow_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    wf = result.scalar_one_or_none()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return {"data": {**_to_response(wf), "yaml_definition": wf.yaml_definition}, "error": None, "meta": {}}


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workflow(workflow_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    wf = result.scalar_one_or_none()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    await db.delete(wf)
