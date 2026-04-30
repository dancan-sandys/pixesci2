"""CellProfiler connector — Tier 2 CLI (headless mode).

CellProfiler headless invocation:
    cellprofiler -c -r -p <pipeline.cppipe> -i <input_dir> -o <output_dir>
"""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any

from loguru import logger

from app.connectors.cli_base import CLIResult, collect_output_files, find_executable, run_cli

_CP_CANDIDATES = ["cellprofiler", "CellProfiler"]


class CellProfilerConnector:
    name = "cellprofiler"
    tier = 2

    async def is_available(self) -> bool:
        return find_executable(*_CP_CANDIDATES) is not None

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        exe = find_executable(*_CP_CANDIDATES)
        if not exe:
            raise RuntimeError("CellProfiler not found on PATH.")

        pipeline_path = config.get("pipeline_path") or inputs.get("pipeline_path")
        if not pipeline_path:
            raise ValueError("CellProfiler connector requires 'pipeline_path' in config or inputs")

        input_dir = inputs.get("input_dir")
        if not input_dir:
            raise ValueError("CellProfiler connector requires 'input_dir' in inputs")

        output_dir = Path(inputs.get("output_dir", Path(input_dir).parent / "cp_output"))
        output_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            exe,
            "-c", "-r",
            "-p", pipeline_path,
            "-i", input_dir,
            "-o", str(output_dir),
        ]

        logger.info(f"CellProfiler: running {' '.join(cmd)}")
        result: CLIResult = await run_cli(cmd, timeout=config.get("timeout", 600))

        if not result.success:
            raise RuntimeError(f"CellProfiler failed (rc={result.returncode}):\n{result.stderr or result.stdout}")

        artifacts = collect_output_files(output_dir, ["*.csv", "*.png", "*.pdf"])
        measurements = _parse_cp_csv(output_dir)

        return {
            "stdout": result.stdout,
            "output_dir": str(output_dir),
            "artifacts": artifacts,
            "measurements": measurements,
        }


def _parse_cp_csv(output_dir: Path) -> dict[str, list[dict]]:
    """Parse CellProfiler per-image and per-object CSV outputs into dicts."""
    tables: dict[str, list[dict]] = {}
    for csv_path in output_dir.glob("*.csv"):
        try:
            text = csv_path.read_text(encoding="utf-8")
            reader = csv.DictReader(io.StringIO(text))
            tables[csv_path.stem] = list(reader)
        except Exception:
            pass
    return tables
