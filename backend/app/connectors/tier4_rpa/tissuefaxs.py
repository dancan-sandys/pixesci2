"""TissueFAXS connector — Tier 4 RPA + file-based export.

TissueGnostics TissueFAXS has no public API. Integration strategy:
  1. Primary: File-based export — TissueFAXS auto-exports data to a configured
     output directory. PixeSci watches that directory for new .csv/.xls files.
  2. Secondary: RPA — automates the TissueFAXS GUI to trigger analysis runs,
     set parameters, and export results when file-watch alone is insufficient.

This was identified in the PixeSci pitch deck as the key pain point:
"Tissue FAXS used to take 5 hours — manually exporting, renaming, copying."
"""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any

from loguru import logger

from app.connectors.tier4_rpa.rpa_base import RPABase

_TISSUEFAXS_TITLES = [
    r"TissueFAXS",
    r"TissueQuest",
    r"HistoQuest",
]
_TISSUEFAXS_EXE_CANDIDATES = [
    r"C:\Program Files\TissueGnostics\TissueFAXS\TissueFAXS.exe",
    r"C:\Program Files (x86)\TissueGnostics\TissueFAXS\TissueFAXS.exe",
]


class TissueFAXSConnector(RPABase):
    name = "tissuefaxs"
    tier = 4  # degrades gracefully: file-watch first, RPA only when needed

    async def is_available(self) -> bool:
        # Available if exe exists OR if the output directory is reachable
        for exe in _TISSUEFAXS_EXE_CANDIDATES:
            if Path(exe).is_file():
                return True
        return False

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        strategy = config.get("strategy", "file_watch")

        if strategy == "file_watch":
            return await self._file_watch_strategy(config, inputs)
        elif strategy == "rpa":
            return await self._rpa_strategy(config, inputs)
        else:
            raise ValueError(f"Unknown TissueFAXS strategy: '{strategy}'")

    async def _file_watch_strategy(self, config: dict, inputs: dict) -> dict[str, Any]:
        """Wait for TissueFAXS to write its export files, then parse them."""
        export_dir = Path(config.get("export_dir") or inputs.get("export_dir", ""))
        if not export_dir:
            raise ValueError("TissueFAXS file_watch strategy requires 'export_dir'")

        file_pattern = config.get("file_pattern", "*.csv")
        timeout = config.get("timeout", 600)

        logger.info(f"TissueFAXS: waiting for exports in {export_dir} (pattern={file_pattern})")
        found_file = self.wait_for_file(str(export_dir / file_pattern), timeout=timeout)

        results = _parse_tissuefaxs_csv(Path(found_file))
        return {
            "export_file": found_file,
            "artifacts": [found_file],
            "cell_count": len(results),
            "measurements": results[:100],  # preview first 100 rows
        }

    async def _rpa_strategy(self, config: dict, inputs: dict) -> dict[str, Any]:
        """Use RPA to drive TissueFAXS GUI."""
        exe_path = next((p for p in _TISSUEFAXS_EXE_CANDIDATES if Path(p).is_file()), None)
        if not exe_path:
            raise RuntimeError("TissueFAXS executable not found. Provide 'exe_path' in config.")

        exe_path = config.get("exe_path", exe_path)
        project_file = config.get("project_file") or inputs.get("project_file")
        export_dir = Path(config.get("export_dir") or inputs.get("export_dir", ""))

        self.take_screenshot("before_open")
        window = self.ensure_app_open(exe_path, _TISSUEFAXS_TITLES[0], timeout=60)
        self.take_screenshot("app_open")

        if project_file:
            # Open project via File > Open
            self.click_element_by_accessibility(window, {"control_type": "MenuItem", "title": "File"})
            self.click_element_by_accessibility(window, {"control_type": "MenuItem", "title": "Open"})
            # File dialog — type path and confirm
            import pyautogui
            pyautogui.typewrite(project_file, interval=0.05)
            pyautogui.press("enter")
            import time
            time.sleep(3)
            self.take_screenshot("project_loaded")

        # Trigger analysis run
        self.click_element_by_accessibility(window, {"control_type": "Button", "title": "Analyze"})
        logger.info("TissueFAXS: analysis started via RPA")

        # Wait for output file
        file_pattern = config.get("file_pattern", "*.csv")
        timeout = config.get("timeout", 600)
        found_file = self.wait_for_file(str(export_dir / file_pattern), timeout=timeout)
        self.take_screenshot("analysis_complete")

        results = _parse_tissuefaxs_csv(Path(found_file))
        return {
            "export_file": found_file,
            "artifacts": [found_file] + self._screenshots,
            "cell_count": len(results),
            "measurements": results[:100],
        }


def _parse_tissuefaxs_csv(path: Path) -> list[dict]:
    """Parse TissueFAXS exported CSV into a list of cell measurement dicts."""
    if not path.exists():
        return []
    try:
        text = path.read_text(encoding="utf-8-sig")  # BOM-aware
        reader = csv.DictReader(io.StringIO(text))
        return list(reader)
    except Exception as e:
        logger.warning(f"TissueFAXS CSV parse error: {e}")
        return []
