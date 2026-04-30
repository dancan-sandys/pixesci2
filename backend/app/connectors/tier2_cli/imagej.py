"""ImageJ / Fiji connector — Tier 2 CLI (headless mode).

Fiji headless invocation:
    ImageJ-win64.exe --headless --console -macro <macro.ijm> [args]

Macro templating: step config provides either a macro_path (path to an .ijm
file) or macro_content (inline IJM text). Input/output paths are injected as
macro argument strings via the `args` field.
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Any

from loguru import logger

from app.connectors.cli_base import CLIResult, collect_output_files, find_executable, run_cli

# Common Fiji install locations on Windows
_FIJI_CANDIDATES = [
    "ImageJ-win64",
    "fiji",
    r"C:\Fiji.app\ImageJ-win64",
    r"C:\Program Files\Fiji.app\ImageJ-win64",
]


class ImageJConnector:
    name = "imagej"
    tier = 2

    async def is_available(self) -> bool:
        return find_executable(*_FIJI_CANDIDATES) is not None

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        exe = find_executable(*_FIJI_CANDIDATES)
        if not exe:
            raise RuntimeError("Fiji/ImageJ executable not found. Install Fiji and ensure it is on PATH.")

        macro_path = config.get("macro_path")
        macro_content = config.get("macro_content")
        macro_args = config.get("macro_args", "")
        output_dir = Path(inputs.get("output_dir", tempfile.mkdtemp()))
        output_dir.mkdir(parents=True, exist_ok=True)

        # Write inline macro to temp file if no path given
        _tmp_macro: Path | None = None
        if not macro_path:
            if not macro_content:
                raise ValueError("ImageJ connector requires either 'macro_path' or 'macro_content' in config")
            _tmp_macro = output_dir / "_pixesci_macro.ijm"
            _tmp_macro.write_text(macro_content, encoding="utf-8")
            macro_path = str(_tmp_macro)

        # Substitute $input_file placeholder if present
        input_file = inputs.get("input_file", "")
        if input_file and not macro_args:
            macro_args = input_file

        cmd = [exe, "--headless", "--console", "-macro", macro_path]
        if macro_args:
            cmd.append(macro_args)

        logger.info(f"ImageJ: running {' '.join(cmd)}")
        result: CLIResult = await run_cli(cmd, cwd=output_dir, timeout=config.get("timeout", 300))

        if _tmp_macro and _tmp_macro.exists():
            _tmp_macro.unlink()

        if not result.success:
            raise RuntimeError(f"ImageJ failed (rc={result.returncode}):\n{result.stderr or result.stdout}")

        output_patterns = config.get("output_patterns", ["*.tif", "*.tiff", "*.png", "*.csv", "*.txt"])
        artifacts = collect_output_files(output_dir, output_patterns)

        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "output_dir": str(output_dir),
            "artifacts": artifacts,
        }
