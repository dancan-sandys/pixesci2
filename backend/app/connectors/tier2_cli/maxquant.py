"""MaxQuant connector — Tier 2 CLI.

MaxQuant invocation (Windows):
    dotnet MaxQuantCmd.exe mqpar.xml

MaxQuant is free for academic AND commercial use (Max Planck Institute).
"""

from __future__ import annotations

import csv
import io
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from loguru import logger

from app.connectors.cli_base import CLIResult, collect_output_files, find_executable, run_cli

_MQ_COMMON_PATHS = [
    r"C:\Program Files\MaxQuant\MaxQuantCmd.exe",
    r"C:\MaxQuant\MaxQuantCmd.exe",
]


def _find_maxquant() -> str | None:
    for path in _MQ_COMMON_PATHS:
        if Path(path).is_file():
            return path
    return None


def _patch_mqpar(mqpar_path: Path, raw_files: list[str], output_dir: Path) -> Path:
    """Return a copy of mqpar.xml with rawFiles and output path updated."""
    tree = ET.parse(mqpar_path)
    root = tree.getroot()

    # Update file paths
    filePaths = root.find(".//filePaths")
    if filePaths is not None and raw_files:
        filePaths.clear()
        for rf in raw_files:
            child = ET.SubElement(filePaths, "string")
            child.text = rf

    # Update output folder
    for tag in root.iter("fixedCombinedFolder"):
        tag.text = str(output_dir)

    patched = output_dir / "mqpar_patched.xml"
    tree.write(str(patched), encoding="unicode", xml_declaration=True)
    return patched


class MaxQuantConnector:
    name = "maxquant"
    tier = 2

    async def is_available(self) -> bool:
        if _find_maxquant():
            return True
        # Also accept if dotnet + path provided
        return find_executable("dotnet") is not None and bool(find_executable("MaxQuantCmd.exe"))

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        mq_exe = _find_maxquant()
        mqpar_path = Path(config.get("mqpar_path") or inputs.get("mqpar_path", ""))
        raw_files: list[str] = inputs.get("raw_files", [])

        output_dir = Path(inputs.get("output_dir", tempfile.mkdtemp()))
        output_dir.mkdir(parents=True, exist_ok=True)

        if not mqpar_path.is_file():
            raise ValueError(f"MaxQuant mqpar.xml not found: {mqpar_path}")

        patched_mqpar = _patch_mqpar(mqpar_path, raw_files, output_dir)

        if mq_exe:
            cmd = [mq_exe, str(patched_mqpar)]
        else:
            dotnet = find_executable("dotnet")
            mq_cmd = find_executable("MaxQuantCmd.exe") or config.get("maxquant_cmd")
            if not dotnet or not mq_cmd:
                raise RuntimeError("MaxQuant executable not found.")
            cmd = [dotnet, mq_cmd, str(patched_mqpar)]

        logger.info(f"MaxQuant: running {' '.join(cmd)}")
        result: CLIResult = await run_cli(cmd, timeout=config.get("timeout", 7200))

        if not result.success:
            raise RuntimeError(f"MaxQuant failed (rc={result.returncode}):\n{result.stderr or result.stdout}")

        txt_dir = output_dir / "txt"
        artifacts = collect_output_files(output_dir, ["**/*.txt", "**/*.tsv"])
        protein_groups = _parse_mq_table(txt_dir / "proteinGroups.txt")

        return {
            "output_dir": str(output_dir),
            "artifacts": artifacts,
            "protein_groups_count": len(protein_groups),
            "protein_groups_preview": protein_groups[:5],
            "stdout": result.stdout,
        }


def _parse_mq_table(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        text = path.read_text(encoding="utf-8")
        reader = csv.DictReader(io.StringIO(text), delimiter="\t")
        return list(reader)
    except Exception:
        return []
