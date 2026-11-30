"""Boot the real server (real lifespan, env-driven config) and count what it exposes.

The counts are re-derived by scanning src/ for decorators at test time, so a
module that fails to import or a decorator that silently fails to register
shows up as a mismatch rather than a smaller number nobody notices. Reading
every resource is also what proves the packaged markdown files exist.
"""

from __future__ import annotations

import json
import re
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
import respx
from fastmcp import Client
from httpx import Response

from mcp_coda.servers import lifespan, mcp
from tests.conftest import TEST_BASE_URL

SERVERS = Path(__file__).resolve().parents[2] / "src" / "mcp_coda" / "servers"


def _decorators(kind: str) -> int:
    pattern = re.compile(rf"@mcp\.{kind}\(")
    return sum(len(pattern.findall(p.read_text(encoding="utf-8"))) for p in SERVERS.glob("*.py"))


@pytest.fixture
async def live_client(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[Client]:
    monkeypatch.setenv("CODA_API_TOKEN", "tok")
    monkeypatch.setenv("CODA_BASE_URL", TEST_BASE_URL)
    monkeypatch.delenv("CODA_READ_ONLY", raising=False)
    monkeypatch.delenv("MCP_READ_ONLY", raising=False)
    with respx.mock(base_url=TEST_BASE_URL, assert_all_called=False) as router:
        router.get("/docs").mock(return_value=Response(200, json={"items": [{"id": "d1"}]}))
        router.get("/docs/d1/tables").mock(return_value=Response(200, json={"items": []}))
        async with Client(mcp) as client:
            yield client


async def test_tool_count_matches_source(live_client: Client) -> None:
    expected = _decorators("tool")
    assert expected > 0
    tools = await live_client.list_tools()
    assert len(tools) == expected
    assert len({t.name for t in tools}) == expected


async def test_every_resource_reads(live_client: Client) -> None:
    resources = await live_client.list_resources()
    templates = await live_client.list_resource_templates()
    assert resources and templates
    assert len(resources) + len(templates) == _decorators("resource")
    uris = [str(r.uri) for r in resources] + ["coda://docs/d1/schema"]
    for uri in uris:
        text = (await live_client.read_resource(uri))[0].text
        assert text, uri
        if uri.startswith("coda://"):
            assert "isError" not in json.loads(text), uri


async def test_prompts_registered(live_client: Client) -> None:
    prompts = await live_client.list_prompts()
    assert prompts
    assert len(prompts) == _decorators("prompt")


async def test_lifespan_never_logs_the_token(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Startup INFO names the base URL and read-only mode, never the token value."""
    secret = "sk-coda-SECRET-7f3a9b2c"
    monkeypatch.setenv("CODA_API_TOKEN", secret)
    monkeypatch.setenv("CODA_BASE_URL", TEST_BASE_URL)
    monkeypatch.delenv("CODA_READ_ONLY", raising=False)
    monkeypatch.delenv("MCP_READ_ONLY", raising=False)
    with caplog.at_level("INFO", logger="mcp_coda.servers"):
        async with lifespan(mcp):
            pass
    assert any("starting" in r.message for r in caplog.records), "lifespan logged nothing"
    assert secret not in caplog.text


async def test_2026_07_28_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    """Prove the server works in MCP 2026-07-28 mode."""
    monkeypatch.setenv("CODA_API_TOKEN", "tok")
    monkeypatch.setenv("CODA_BASE_URL", TEST_BASE_URL)
    monkeypatch.delenv("CODA_READ_ONLY", raising=False)
    monkeypatch.delenv("MCP_READ_ONLY", raising=False)
    with respx.mock(base_url=TEST_BASE_URL, assert_all_called=False) as router:
        router.get("/docs").mock(return_value=Response(200, json={"items": []}))
        async with Client(mcp, mode="2026-07-28") as client:
            tools = await client.list_tools()
            assert len(tools) == _decorators("tool")


async def test_listen_disabled_capabilities_false(monkeypatch: pytest.MonkeyPatch) -> None:
    """fastmcp >= 4.2.5 advertises listChanged/subscribe unless subscriptions/listen is off.

    The lists never change after startup and nothing is subscribable, so a 2026-07-28 client
    must see all of them false (the conformance suite's list-changed checks run only when true).
    """
    monkeypatch.setenv("CODA_API_TOKEN", "tok")
    monkeypatch.setenv("CODA_BASE_URL", TEST_BASE_URL)
    async with Client(mcp) as client:  # default "auto" probes server/discover (2026-07-28)
        discovered = client.session.discover_result
        assert discovered is not None
        caps = discovered.capabilities
        assert caps.prompts is not None and not caps.prompts.list_changed
        assert caps.tools is not None and not caps.tools.list_changed
        assert caps.resources is not None and not caps.resources.list_changed
        assert not caps.resources.subscribe


async def test_server_identity_and_cache_hints(live_client: Client) -> None:
    """serverInfo reports the installed package version and the website (#156); list
    results carry the 2026-07-28 cache hints ttlMs=300000 / cacheScope=private (#155).
    """
    from importlib.metadata import version as pkg_version

    result = await live_client.session.list_tools()
    assert result.ttl_ms == 300000
    assert result.cache_scope == "private"
    info = result.meta["io.modelcontextprotocol/serverInfo"]
    assert info["version"] == pkg_version("mcp-coda")
    assert info["websiteUrl"] == "https://vish288.github.io/mcp-install?server=mcp-coda"
    assert info["icons"][0]["src"].endswith("mcp-coda/main/assets/icon.svg")
