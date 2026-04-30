"""Shared subprocess runner for all Tier 2 CLI connectors."""

from __future__ import annotations

import asyncio
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class CLIResult:
    returncode: int
    stdout: str
    stderr: str
    success: bool = field(init=False)

    def __post_init__(self):
        self.success = self.returncode == 0


async def run_cli(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    timeout: int = 300,
    env: dict[str, str] | None = None,
) -> CLIResult:
    """Run a subprocess asynchronously and return stdout/stderr."""
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(cwd) if cwd else None,
        env=env,
    )
    try:
        stdout_bytes, stderr_bytes = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.communicate()
        raise TimeoutError(f"Command timed out after {timeout}s: {' '.join(cmd)}")

    return CLIResult(
        returncode=proc.returncode,
        stdout=stdout_bytes.decode("utf-8", errors="replace").strip(),
        stderr=stderr_bytes.decode("utf-8", errors="replace").strip(),
    )


def find_executable(*candidates: str) -> str | None:
    """Return the first candidate that resolves on PATH, or None."""
    for name in candidates:
        path = shutil.which(name)
        if path:
            return path
    return None


def collect_output_files(directory: Path, patterns: list[str]) -> list[str]:
    """Glob for output files and return their absolute path strings."""
    files: list[str] = []
    for pattern in patterns:
        files.extend(str(p) for p in directory.glob(pattern) if p.is_file())
    return sorted(files)
