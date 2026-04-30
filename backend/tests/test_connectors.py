"""Connector unit tests — no external tools required."""

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.connectors.bootstrap import bootstrap_connectors
from app.connectors.registry import get_connector, list_connectors, _registry


@pytest.fixture(autouse=True)
def fresh_registry():
    """Clear and re-populate registry for each test."""
    _registry.clear()
    bootstrap_connectors()
    yield
    _registry.clear()


# ── Registry tests ─────────────────────────────────────────────

def test_registry_discovers_all_connectors():
    connectors = list_connectors()
    names = {c["name"] for c in connectors}
    assert "imagej" in names
    assert "cellprofiler" in names
    assert "elabftw" in names
    assert "tissuefaxs" in names
    assert "generic_rest" in names


def test_registry_get_known_connector():
    c = get_connector("imagej")
    assert c.name == "imagej"
    assert c.tier == 2


def test_registry_get_unknown_raises():
    with pytest.raises(ValueError, match="No connector registered"):
        get_connector("nonexistent_tool_xyz")


def test_connector_tiers_are_correct():
    assert get_connector("elabftw").tier == 1
    assert get_connector("generic_rest").tier == 1
    assert get_connector("imagej").tier == 2
    assert get_connector("lammps").tier == 2
    assert get_connector("tissuefaxs").tier == 4


# ── Availability tests (no external software) ──────────────────

@pytest.mark.asyncio
async def test_generic_rest_always_available():
    c = get_connector("generic_rest")
    assert await c.is_available() is True


@pytest.mark.asyncio
async def test_elabftw_unavailable_without_key(monkeypatch):
    from app.config import settings
    monkeypatch.setattr(settings, "ELABFTW_API_KEY", "")
    c = get_connector("elabftw")
    assert await c.is_available() is False


# ── generic_rest functional test ───────────────────────────────

@pytest.mark.asyncio
async def test_generic_rest_get():
    """Verify generic_rest issues correct HTTP request and parses response."""
    import httpx
    from unittest.mock import AsyncMock, MagicMock

    mock_response = MagicMock(spec=httpx.Response)
    mock_response.status_code = 200
    mock_response.headers = {}
    mock_response.json.return_value = {"status": "ok"}
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient.request", new_callable=AsyncMock, return_value=mock_response):
        c = get_connector("generic_rest")
        result = await c.run(
            config={"url": "http://example.com/api", "method": "GET"},
            inputs={},
        )
    assert result["status_code"] == 200
    assert result["response"]["status"] == "ok"


# ── ImageJ availability (no Fiji required) ─────────────────────

@pytest.mark.asyncio
async def test_imagej_unavailable_when_no_fiji():
    """On a system without Fiji, is_available() should return False."""
    with patch("app.connectors.cli_base.shutil.which", return_value=None):
        c = get_connector("imagej")
        assert await c.is_available() is False


@pytest.mark.asyncio
async def test_imagej_run_fails_without_content():
    """imagej.run() must raise if neither macro_path nor macro_content given."""
    with patch("app.connectors.cli_base.shutil.which", return_value="fiji"):
        c = get_connector("imagej")
        with pytest.raises((ValueError, RuntimeError)):
            await c.run(config={}, inputs={})
