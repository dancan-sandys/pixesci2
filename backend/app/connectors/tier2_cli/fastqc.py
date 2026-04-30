"""FastQC / Trimmomatic / BWA / GATK connector — Tier 2 CLI.

Covers the core genomics QC/alignment pipeline:
    FastQC → Trimmomatic → BWA mem → GATK HaplotypeCaller

Each sub-tool is a separate connector keyed by name.
"""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from typing import Any

from loguru import logger

from app.connectors.cli_base import CLIResult, collect_output_files, find_executable, run_cli


class FastQCConnector:
    name = "fastqc"
    tier = 2

    async def is_available(self) -> bool:
        return find_executable("fastqc") is not None

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        exe = find_executable("fastqc")
        if not exe:
            raise RuntimeError("fastqc not found on PATH.")

        input_files: list[str] = inputs.get("fastq_files") or [inputs["input_file"]]
        output_dir = Path(inputs.get("output_dir", Path(input_files[0]).parent / "fastqc_out"))
        output_dir.mkdir(parents=True, exist_ok=True)

        threads = config.get("threads", 4)
        cmd = [exe, "--outdir", str(output_dir), "--threads", str(threads)] + input_files

        logger.info(f"FastQC: running {' '.join(cmd)}")
        result: CLIResult = await run_cli(cmd, timeout=config.get("timeout", 600))

        if not result.success:
            raise RuntimeError(f"FastQC failed (rc={result.returncode}):\n{result.stderr}")

        artifacts = collect_output_files(output_dir, ["*.html", "*.zip"])
        summary = _parse_fastqc_summary(output_dir)

        return {"output_dir": str(output_dir), "artifacts": artifacts, "qc_summary": summary}


def _parse_fastqc_summary(output_dir: Path) -> list[dict]:
    summaries: list[dict] = []
    for zip_path in output_dir.glob("*.zip"):
        try:
            with zipfile.ZipFile(zip_path) as zf:
                names = zf.namelist()
                summary_file = next((n for n in names if n.endswith("summary.txt")), None)
                if summary_file:
                    text = zf.read(summary_file).decode("utf-8")
                    for line in text.strip().splitlines():
                        parts = line.split("\t")
                        if len(parts) == 3:
                            summaries.append({"status": parts[0], "module": parts[1], "file": parts[2]})
        except Exception:
            pass
    return summaries


class TrimmomaticConnector:
    name = "trimmomatic"
    tier = 2

    async def is_available(self) -> bool:
        return find_executable("trimmomatic") is not None or find_executable("TrimmomaticSE") is not None

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        exe = find_executable("trimmomatic") or find_executable("TrimmomaticSE")
        if not exe:
            raise RuntimeError("Trimmomatic not found on PATH.")

        mode = config.get("mode", "SE")  # SE or PE
        input_file = inputs["input_file"]
        output_dir = Path(inputs.get("output_dir", Path(input_file).parent / "trimmed"))
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = str(output_dir / (Path(input_file).stem + "_trimmed.fastq.gz"))

        adapters = config.get("adapters", "ILLUMINACLIP:TruSeq3-SE.fa:2:30:10")
        steps = config.get("steps", ["LEADING:3", "TRAILING:3", "SLIDINGWINDOW:4:15", "MINLEN:36"])

        cmd = [exe, mode, input_file, output_file, adapters] + steps

        logger.info(f"Trimmomatic: running {' '.join(cmd)}")
        result: CLIResult = await run_cli(cmd, timeout=config.get("timeout", 1200))

        if not result.success:
            raise RuntimeError(f"Trimmomatic failed (rc={result.returncode}):\n{result.stderr}")

        return {"output_file": output_file, "artifacts": [output_file], "stderr": result.stderr}


class BWAConnector:
    name = "bwa"
    tier = 2

    async def is_available(self) -> bool:
        return find_executable("bwa") is not None

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        exe = find_executable("bwa")
        if not exe:
            raise RuntimeError("bwa not found on PATH.")

        reference = config.get("reference") or inputs["reference"]
        input_file = inputs["input_file"]
        output_dir = Path(inputs.get("output_dir", Path(input_file).parent / "aligned"))
        output_dir.mkdir(parents=True, exist_ok=True)
        sam_out = str(output_dir / (Path(input_file).stem + ".sam"))

        threads = config.get("threads", 8)
        cmd = [exe, "mem", "-t", str(threads), reference, input_file]

        logger.info(f"BWA: running alignment")
        result: CLIResult = await run_cli(cmd, timeout=config.get("timeout", 7200))

        if not result.success:
            raise RuntimeError(f"BWA failed (rc={result.returncode}):\n{result.stderr}")

        Path(sam_out).write_text(result.stdout, encoding="utf-8")
        return {"sam_file": sam_out, "artifacts": [sam_out], "stderr": result.stderr}


class GATKConnector:
    name = "gatk"
    tier = 2

    async def is_available(self) -> bool:
        return find_executable("gatk") is not None

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        exe = find_executable("gatk")
        if not exe:
            raise RuntimeError("GATK not found on PATH.")

        tool = config.get("tool", "HaplotypeCaller")
        bam_file = inputs["bam_file"]
        reference = config.get("reference") or inputs["reference"]
        output_dir = Path(inputs.get("output_dir", Path(bam_file).parent / "gatk_out"))
        output_dir.mkdir(parents=True, exist_ok=True)
        vcf_out = str(output_dir / (Path(bam_file).stem + ".vcf.gz"))

        cmd = [exe, tool, "-I", bam_file, "-R", reference, "-O", vcf_out]
        for k, v in config.get("extra_args", {}).items():
            cmd += [f"--{k}", str(v)]

        logger.info(f"GATK {tool}: running")
        result: CLIResult = await run_cli(cmd, timeout=config.get("timeout", 7200))

        if not result.success:
            raise RuntimeError(f"GATK failed (rc={result.returncode}):\n{result.stderr}")

        return {"vcf_file": vcf_out, "artifacts": [vcf_out], "stderr": result.stderr}
