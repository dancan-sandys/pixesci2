"""OVITO connector — Tier 1 Python SDK (OVITO Basic is free).

OVITO Basic ships with a full Python scripting API (ovito package).
This connector runs OVITO pipelines in-process.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from loguru import logger


def _ovito_available() -> bool:
    try:
        import ovito  # noqa: F401
        return True
    except ImportError:
        return False


class OVITOConnector:
    name = "ovito"
    tier = 1

    async def is_available(self) -> bool:
        return _ovito_available()

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        if not _ovito_available():
            raise RuntimeError("ovito Python package not installed. Run: pip install ovito")

        import ovito.io as oio
        import ovito.modifiers as mod

        input_file = inputs.get("input_file")
        if not input_file:
            raise ValueError("OVITO connector requires 'input_file' in inputs")

        output_file = inputs.get("output_file") or config.get("output_file")
        modifiers: list[str] = config.get("modifiers", [])

        logger.info(f"OVITO: loading {input_file}")
        pipeline = oio.import_file(input_file)

        for modifier_name in modifiers:
            modifier_cls = getattr(mod, modifier_name, None)
            if modifier_cls is None:
                raise ValueError(f"Unknown OVITO modifier: '{modifier_name}'")
            kwargs = config.get("modifier_params", {}).get(modifier_name, {})
            pipeline.modifiers.append(modifier_cls(**kwargs))

        data = pipeline.compute()

        result: dict[str, Any] = {
            "num_particles": int(data.particles.count) if data.particles else 0,
            "attributes": dict(data.attributes),
            "artifacts": [],
        }

        if output_file:
            oio.export_file(pipeline, output_file, config.get("output_format", "lammps/dump"))
            result["output_file"] = output_file
            result["artifacts"] = [output_file]
            logger.info(f"OVITO: exported to {output_file}")

        return result
