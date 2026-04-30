import pytest
from app.core.schema_validator import validate_workflow


VALID_WORKFLOW = {
    "name": "Test Workflow",
    "version": "1.0.0",
    "steps": [
        {"id": "step1", "connector": "imagej", "config": {}},
    ],
}


def test_valid_workflow():
    assert validate_workflow(VALID_WORKFLOW) == []


def test_missing_name():
    data = {**VALID_WORKFLOW}
    del data["name"]
    errors = validate_workflow(data)
    assert any("name" in e for e in errors)


def test_missing_steps():
    data = {**VALID_WORKFLOW, "steps": []}
    errors = validate_workflow(data)
    assert any("steps" in e for e in errors)


def test_duplicate_step_id():
    data = {
        **VALID_WORKFLOW,
        "steps": [
            {"id": "step1", "connector": "imagej"},
            {"id": "step1", "connector": "cellprofiler"},
        ],
    }
    errors = validate_workflow(data)
    assert any("duplicate" in e for e in errors)


def test_invalid_trigger():
    data = {**VALID_WORKFLOW, "trigger": "webhook"}
    errors = validate_workflow(data)
    assert any("trigger" in e for e in errors)


def test_invalid_on_failure():
    data = {
        **VALID_WORKFLOW,
        "steps": [{"id": "s1", "connector": "imagej", "on_failure": "explode"}],
    }
    errors = validate_workflow(data)
    assert any("on_failure" in e for e in errors)
