"""LAMMPS connector — Tier 2 CLI.

LAMMPS invocation:
    lmp -in input.lammps [-log output.log] [-var key value ...]
"""

from __future__ import annotations

import re
import tempfile
from pathlib import Path
from typing import Any

from loguru import logger

from app.connectors.cli_base import CLIResult, collect_output_files, find_executable, run_cli

_LAMMPS_CANDIDATES = ["lmp", "lammps", "lmp_mpi", "lmp_serial"]


def _parse_thermo(log_text: str) -> list[dict[str, float]]:
    """Extract thermo data rows from LAMMPS log output."""
    lines = log_text.splitlines()
    header: list[str] = []
    rows: list[dict[str, float]] = []
    in_run = False

    for line in lines:
        line = line.strip()
        if line.startswith("Step"):
            header = line.split()
            in_run = True
            continue
        if in_run:
            if line.startswith("Loop time"):
                in_run = False
                continue
            parts = line.split()
            if len(parts) == len(header):
                try:
                    rows.append({h: float(v) for h, v in zip(header, parts)})
                except ValueError:
                    pass
    return rows


class LAMMPSConnector:
    name = "lammps"
    tier = 2

    async def is_available(self) -> bool:
        return find_executable(*_LAMMPS_CANDIDATES) is not None

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        exe = find_executable(*_LAMMPS_CANDIDATES)
        if not exe:
            raise RuntimeError("LAMMPS executable not found on PATH.")

        input_script = config.get("input_script") or inputs.get("input_script")
        script_path = config.get("script_path") or inputs.get("script_path")

        work_dir = Path(inputs.get("work_dir", tempfile.mkdtemp()))
        work_dir.mkdir(parents=True, exist_ok=True)

        if not script_path:
            if not input_script:
                raise ValueError("LAMMPS connector requires 'script_path' or 'input_script' in config/inputs")
            script_path = str(work_dir / "input.lammps")
            Path(script_path).write_text(input_script, encoding="utf-8")

        log_path = work_dir / "lammps.log"
        cmd = [exe, "-in", script_path, "-log", str(log_path)]

        # Inject extra variables from config
        for k, v in config.get("variables", {}).items():
            cmd += ["-var", k, str(v)]

        logger.info(f"LAMMPS: running {' '.join(cmd)}")
        result: CLIResult = await run_cli(cmd, cwd=work_dir, timeout=config.get("timeout", 3600))

        if not result.success:
            raise RuntimeError(f"LAMMPS failed (rc={result.returncode}):\n{result.stderr or result.stdout}")

        log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else result.stdout
        thermo = _parse_thermo(log_text)
        artifacts = collect_output_files(work_dir, ["*.dump", "*.log", "*.data", "*.restart"])

        return {
            "work_dir": str(work_dir),
            "thermo_data": thermo,
            "artifacts": artifacts,
            "stdout": result.stdout,
        }
