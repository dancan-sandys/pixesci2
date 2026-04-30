"""RPA base layer — Tier 4 connector foundation.

Uses pywinauto (Windows Accessibility API) as primary strategy.
Falls back to OpenCV template matching for non-accessible elements.

All UI interactions are logged with screenshots saved as execution artifacts.
"""

from __future__ import annotations

import asyncio
import re
import time
from pathlib import Path
from typing import Any

from loguru import logger


class RPABase:
    """Base class for all Tier 4 RPA connectors."""

    name = "rpa_base"
    tier = 4

    def __init__(self, artifacts_dir: Path | None = None):
        self._artifacts_dir = artifacts_dir or Path.cwd()
        self._screenshots: list[str] = []

    # ── Window management ──────────────────────────────────────

    def find_window(self, title_pattern: str, timeout: int = 10):
        """Find a top-level window by title regex. Returns pywinauto app handle."""
        from pywinauto import Desktop

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for win in Desktop(backend="uia").windows():
                try:
                    if re.search(title_pattern, win.window_text(), re.IGNORECASE):
                        return win
                except Exception:
                    pass
            time.sleep(0.5)
        raise TimeoutError(f"Window matching '{title_pattern}' not found within {timeout}s")

    def ensure_app_open(self, exe_path: str, title_pattern: str, timeout: int = 30):
        """Launch app if not running, wait until window appears."""
        from pywinauto import Application

        try:
            return self.find_window(title_pattern, timeout=3)
        except TimeoutError:
            pass  # not running — launch it

        logger.info(f"RPA: launching {exe_path}")
        app = Application(backend="uia").start(exe_path)
        return self.find_window(title_pattern, timeout=timeout)

    def close_app(self, title_pattern: str, timeout: int = 10) -> None:
        try:
            win = self.find_window(title_pattern, timeout=timeout)
            win.close()
        except TimeoutError:
            pass

    # ── Element interaction ────────────────────────────────────

    def click_element_by_accessibility(self, window, selector: dict) -> None:
        """Click an element by UIA accessibility path.

        selector example: {"control_type": "Button", "title": "OK"}
        """
        element = window.child_window(**selector)
        element.wait("visible", timeout=10)
        element.click_input()
        logger.debug(f"RPA: clicked {selector}")

    def click_element_by_image(
        self, template_path: str, confidence: float = 0.85, timeout: int = 15
    ) -> tuple[int, int]:
        """Find a template image on screen using OpenCV and click it."""
        import cv2
        import numpy as np
        import pyautogui

        template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
        if template is None:
            raise FileNotFoundError(f"Template image not found: {template_path}")

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            screenshot = pyautogui.screenshot()
            screen_gray = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2GRAY)
            result = cv2.matchTemplate(screen_gray, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            if max_val >= confidence:
                h, w = template.shape
                cx, cy = max_loc[0] + w // 2, max_loc[1] + h // 2
                pyautogui.click(cx, cy)
                logger.debug(f"RPA: image-clicked at ({cx}, {cy}) confidence={max_val:.3f}")
                return cx, cy
            time.sleep(0.5)

        raise TimeoutError(f"Template '{template_path}' not found on screen (confidence {confidence})")

    def type_text(self, element, text: str, clear_first: bool = True) -> None:
        if clear_first:
            element.set_text("")
        element.type_keys(text, with_spaces=True)
        logger.debug(f"RPA: typed {len(text)} chars")

    def wait_for_element(self, window, selector: dict, timeout: int = 30):
        element = window.child_window(**selector)
        element.wait("visible enabled", timeout=timeout)
        return element

    def wait_for_file(self, path_pattern: str, timeout: int = 300) -> str:
        """Wait until a file matching the glob appears. Returns the file path."""
        import glob

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            matches = glob.glob(path_pattern)
            if matches:
                logger.info(f"RPA: file appeared: {matches[0]}")
                return matches[0]
            time.sleep(2)
        raise TimeoutError(f"Expected file '{path_pattern}' did not appear within {timeout}s")

    # ── Screenshots ────────────────────────────────────────────

    def take_screenshot(self, label: str) -> str:
        """Save a screenshot to the artifacts directory and return its path."""
        import pyautogui

        self._artifacts_dir.mkdir(parents=True, exist_ok=True)
        ts = int(time.time() * 1000)
        path = str(self._artifacts_dir / f"screenshot_{label}_{ts}.png")
        pyautogui.screenshot(path)
        self._screenshots.append(path)
        logger.info(f"RPA: screenshot saved → {path}")
        return path

    # ── Async bridge ───────────────────────────────────────────

    async def run(self, *, config: dict[str, Any], inputs: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("Subclasses must implement run()")

    async def is_available(self) -> bool:
        try:
            import pywinauto  # noqa: F401
            return True
        except ImportError:
            return False
