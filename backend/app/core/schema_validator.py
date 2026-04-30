"""Validates workflow YAML definitions against the PixeSci workflow schema."""

from __future__ import annotations

from typing import Any

VALID_TRIGGERS = {"manual", "file_watch", "schedule"}
VALID_ON_FAILURE = {"stop", "continue", "retry"}


def validate_workflow(data: dict[str, Any]) -> list[str]:
    """Return a list of validation error strings, empty if valid."""
    errors: list[str] = []

    # Top-level required fields
    for field in ("name", "version", "steps"):
        if field not in data:
            errors.append(f"Missing required field: '{field}'")

    if not isinstance(data.get("name", ""), str) or not data.get("name", "").strip():
        errors.append("'name' must be a non-empty string")

    trigger = data.get("trigger", "manual")
    if trigger not in VALID_TRIGGERS:
        errors.append(f"'trigger' must be one of {VALID_TRIGGERS}, got '{trigger}'")

    steps = data.get("steps")
    if not isinstance(steps, list) or len(steps) == 0:
        errors.append("'steps' must be a non-empty list")
        return errors  # no point validating individual steps

    seen_ids: set[str] = set()
    for i, step in enumerate(steps):
        prefix = f"steps[{i}]"

        if not isinstance(step, dict):
            errors.append(f"{prefix}: must be a mapping")
            continue

        for field in ("id", "connector"):
            if field not in step:
                errors.append(f"{prefix}: missing required field '{field}'")

        step_id = step.get("id", "")
        if not isinstance(step_id, str) or not step_id.strip():
            errors.append(f"{prefix}: 'id' must be a non-empty string")
        elif step_id in seen_ids:
            errors.append(f"{prefix}: duplicate step id '{step_id}'")
        else:
            seen_ids.add(step_id)

        on_failure = step.get("on_failure", "stop")
        if on_failure not in VALID_ON_FAILURE:
            errors.append(f"{prefix}: 'on_failure' must be one of {VALID_ON_FAILURE}")

        retry = step.get("retry", {})
        if not isinstance(retry, dict):
            errors.append(f"{prefix}: 'retry' must be a mapping")
        else:
            count = retry.get("count", 0)
            if not isinstance(count, int) or count < 0:
                errors.append(f"{prefix}.retry: 'count' must be a non-negative integer")

    return errors
