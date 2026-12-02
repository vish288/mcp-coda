"""MCP_TOOLSETS: coarse tool groups (workbench-backlog#160).

``MCP_TOOLSETS`` (or ``--toolsets``) selects named groups of the raw domain tags the tools
already carry, switching ``tools/list`` to an allowlist of just those tools so a client with
a tool budget sees fewer. The ``core`` tags (account) are unioned into every selection.
Resources and prompts stay listed regardless, and ``MCP_READ_ONLY`` still applies after the
selection and only ever removes tools. Unset or ``all`` lists every tool; an unknown group
exits 2 with the valid list.

Each case boots a real ``Client(mcp)`` so the env → lifespan → ``_apply_toolsets`` wiring is
exercised, and restores the module-level server's visibility transforms afterwards.
"""

from __future__ import annotations

from unittest.mock import patch

import pytest
from click.testing import CliRunner
from fastmcp import Client

from mcp_coda import main
from mcp_coda.servers import (
    CORE_TAGS,
    TOOLSET_GROUPS,
    ToolSelectionError,
    UnknownToolsetError,
    mcp,
    parse_toolsets,
    validate_tool_selection,
)

_FRAME_TAGS = {"coda", "read", "write"}

# Per group: (tools listed, tools listed under read-only). Measured against the server.
_EXPECTED = {
    "content": (17, 10),
    "data": (19, 13),
    "admin": (17, 10),
    "analytics": (10, 10),
}
_CORE = (3, 3)
_ALL_TOOLS = 54
_ALL_TOOLS_RO = 34


async def _boot(
    monkeypatch,
    toolsets: str | None,
    *,
    read_only: bool = False,
    tools: str | None = None,
    exclude: str | None = None,
) -> tuple[set[str], int, int]:
    monkeypatch.setenv("CODA_API_TOKEN", "t")
    monkeypatch.delenv("CODA_READ_ONLY", raising=False)
    monkeypatch.delenv("MCP_READ_ONLY", raising=False)
    monkeypatch.delenv("MCP_TOOLSETS", raising=False)
    if toolsets is not None:
        monkeypatch.setenv("MCP_TOOLSETS", toolsets)
    if tools is not None:
        monkeypatch.setenv("MCP_TOOLS", tools)
    if exclude is not None:
        monkeypatch.setenv("MCP_EXCLUDE_TOOLS", exclude)
    if read_only:
        monkeypatch.setenv("MCP_READ_ONLY", "true")
    tx = len(mcp._transforms)
    instructions = mcp.instructions
    try:
        async with Client(mcp) as client:
            tools = {t.name for t in await client.list_tools()}
            res = len(await client.list_resources())
            prm = len(await client.list_prompts())
        return tools, res, prm
    finally:
        del mcp._transforms[tx:]
        mcp.instructions = instructions


@pytest.fixture(scope="module")
async def baseline_counts() -> tuple[int, int]:
    """Resource and prompt counts with no toolset selected — the invariant every case holds."""
    env = {"CODA_API_TOKEN": "t", "MCP_READ_ONLY": "", "MCP_TOOLSETS": ""}
    with patch.dict("os.environ", env, clear=False):
        async with Client(mcp) as client:
            return len(await client.list_resources()), len(await client.list_prompts())


# ── the group map ──────────────────────────────────────────────────────


async def test_every_domain_tag_belongs_to_exactly_one_group():
    all_tools = await mcp._list_tools()
    domain_tags = {t for tool in all_tools for t in (set(tool.tags) - _FRAME_TAGS)}
    for tool in all_tools:
        assert len(set(tool.tags) - _FRAME_TAGS) == 1, tool.name
    group_tags = [tag for tags in TOOLSET_GROUPS.values() for tag in tags]
    assert len(group_tags) == len(set(group_tags)), "a tag appears in two groups"
    assert not (set(group_tags) & CORE_TAGS), "core overlaps a selectable group"
    assert set(group_tags) | CORE_TAGS == domain_tags


# ── selection ────────────────────────────────────────────────────────────


@pytest.mark.parametrize("group", sorted(_EXPECTED))
async def test_group_lists_expected_tools(monkeypatch, baseline_counts, group):
    tools, res, prm = await _boot(monkeypatch, group)
    assert len(tools) == _EXPECTED[group][0]
    assert (res, prm) == baseline_counts


async def test_core_alone_lists_core_tools(monkeypatch):
    tools, _, _ = await _boot(monkeypatch, "core")
    assert len(tools) == _CORE[0]


@pytest.mark.parametrize("raw", [None, "", "  ", "all", "content,all"])
async def test_unset_or_all_lists_everything(monkeypatch, baseline_counts, raw):
    tools, res, prm = await _boot(monkeypatch, raw)
    assert len(tools) == _ALL_TOOLS
    assert (res, prm) == baseline_counts


async def test_core_is_unioned_into_every_selection(monkeypatch):
    core_tools, _, _ = await _boot(monkeypatch, "core")
    content_tools, _, _ = await _boot(monkeypatch, "content")
    assert core_tools < content_tools


# ── read-only still wins after the allowlist ──────────────────────────────


@pytest.mark.parametrize("group", sorted(_EXPECTED))
async def test_group_plus_read_only_drops_writes(monkeypatch, group):
    all_tools = await mcp._list_tools()
    write_names = {t.name for t in all_tools if "write" in t.tags}
    tools, _, _ = await _boot(monkeypatch, group, read_only=True)
    assert len(tools) == _EXPECTED[group][1]
    assert not (tools & write_names)


async def test_all_read_only_count(monkeypatch):
    tools, _, _ = await _boot(monkeypatch, None, read_only=True)
    assert len(tools) == _ALL_TOOLS_RO


# ── parsing / validation ──────────────────────────────────────────────────


@pytest.mark.parametrize("raw", [None, "", "   ", "all", "ALL", " content , all "])
def test_parse_none_means_no_filter(raw):
    assert parse_toolsets(raw) is None


def test_parse_trims_lowercases_and_unions_core():
    assert parse_toolsets(" Content ") == set(TOOLSET_GROUPS["content"]) | set(CORE_TAGS)


def test_parse_core_alone_is_just_core():
    assert parse_toolsets("core") == set(CORE_TAGS)


def test_parse_unknown_raises_with_valid_list():
    with pytest.raises(UnknownToolsetError) as exc:
        parse_toolsets("content,bogus")
    message = str(exc.value)
    assert "bogus" in message
    for name in [*TOOLSET_GROUPS, "core", "all"]:
        assert name in message


def test_cli_unknown_toolset_exits_2():
    with patch.dict("os.environ", {"CODA_API_TOKEN": "t"}, clear=False):
        result = CliRunner().invoke(main, ["--toolsets", "bogus"])
    assert result.exit_code == 2
    assert "bogus" in result.output
    assert "content" in result.output


# ── MCP_TOOLS / MCP_EXCLUDE_TOOLS: filtering by tool name ─────────────────────────────
#
# Order: the MCP_TOOLSETS selection, narrowed to MCP_TOOLS when set, minus MCP_EXCLUDE_TOOLS;
# MCP_READ_ONLY still hides write tools last. A valid name the earlier steps already removed
# has no effect. An unknown name, or a selection that lists no tool, exits 2.

_GET_DOC, _LIST_DOCS, _DELETE_DOC = "coda_get_doc", "coda_list_docs", "coda_delete_doc"
_LIST_TABLES, _INSERT_ROWS = "coda_list_tables", "coda_insert_rows"


async def test_tools_include_only(monkeypatch, baseline_counts):
    tools, res, prm = await _boot(monkeypatch, None, tools=f" {_GET_DOC} , {_LIST_DOCS} ,")
    assert tools == {_GET_DOC, _LIST_DOCS}
    assert (res, prm) == baseline_counts


async def test_exclude_only(monkeypatch, baseline_counts):
    tools, res, prm = await _boot(monkeypatch, None, exclude=f"{_GET_DOC}, {_DELETE_DOC}")
    assert len(tools) == _ALL_TOOLS - 2
    assert not tools & {_GET_DOC, _DELETE_DOC}
    assert (res, prm) == baseline_counts


async def test_include_and_exclude_exclude_wins(monkeypatch):
    tools, _, _ = await _boot(
        monkeypatch,
        None,
        tools=f"{_GET_DOC},{_LIST_DOCS},{_DELETE_DOC}",
        exclude=f"{_LIST_DOCS},{_DELETE_DOC}",
    )
    assert tools == {_GET_DOC}


async def test_tools_narrow_toolsets_to_the_intersection(monkeypatch, baseline_counts):
    """_LIST_TABLES is valid but outside `content`, so it has no effect (not an error)."""
    tools, res, prm = await _boot(monkeypatch, "content", tools=f"{_GET_DOC},{_LIST_TABLES}")
    assert tools == {_GET_DOC}
    assert (res, prm) == baseline_counts


async def test_exclude_trims_toolsets(monkeypatch):
    tools, _, _ = await _boot(monkeypatch, "content", exclude=f"{_DELETE_DOC},{_LIST_TABLES}")
    assert len(tools) == _EXPECTED["content"][0] - 1
    assert _DELETE_DOC not in tools


async def test_tools_with_read_only_still_hides_writes(monkeypatch):
    tools, _, _ = await _boot(monkeypatch, None, tools=f"{_GET_DOC},{_DELETE_DOC}", read_only=True)
    assert tools == {_GET_DOC}


async def test_blank_name_lists_change_nothing(monkeypatch):
    """Unset, empty and separator-only values: every tool listed, in the same order."""
    names = []
    for tools_env, exclude_env in [(None, None), ("", ""), ("  ", " , ")]:
        monkeypatch.setenv("CODA_API_TOKEN", "t")
        for var, value in (("MCP_TOOLS", tools_env), ("MCP_EXCLUDE_TOOLS", exclude_env)):
            if value is None:
                monkeypatch.delenv(var, raising=False)
            else:
                monkeypatch.setenv(var, value)
        tx = len(mcp._transforms)
        try:
            async with Client(mcp) as client:
                names.append([t.name for t in await client.list_tools()])
        finally:
            del mcp._transforms[tx:]
    assert len(names[0]) == _ALL_TOOLS
    assert names[0] == names[1] == names[2]


async def test_reentered_lifespan_keeps_the_lock_after_the_allowlist(monkeypatch):
    """A second lifespan entry on the same server must not let MCP_TOOLS re-list a write tool.

    Each entry re-appends the allowlist; the read-only ``disable`` must be appended after it on
    every entry, not only the first, or the allowlist re-enables ``_DELETE_DOC`` under the lock.
    """
    monkeypatch.setenv("CODA_API_TOKEN", "t")
    monkeypatch.delenv("CODA_READ_ONLY", raising=False)
    monkeypatch.setenv("MCP_READ_ONLY", "true")
    monkeypatch.setenv("MCP_TOOLS", f"{_LIST_DOCS},{_DELETE_DOC}")
    tx = len(mcp._transforms)
    instructions = mcp.instructions
    try:
        async with Client(mcp):
            pass
        async with Client(mcp) as client:
            tools = {t.name for t in await client.list_tools()}
        assert (mcp.instructions or "").count("locked read-only") == 1
    finally:
        del mcp._transforms[tx:]
        mcp.instructions = instructions
    assert tools == {_LIST_DOCS}


async def _registered_tools():
    return await mcp.local_provider.list_tools()


@pytest.mark.parametrize(
    ("include", "exclude", "bad"),
    [("coda_nope", None, "coda_nope"), (None, f"{_GET_DOC}, coda_gone", "coda_gone")],
)
async def test_validate_unknown_name_raises_naming_it(include, exclude, bad):
    with pytest.raises(ToolSelectionError) as exc:
        validate_tool_selection(await _registered_tools(), None, include, exclude, read_only=False)
    assert bad in str(exc.value)
    assert _GET_DOC not in str(exc.value)


async def test_validate_empty_selection_raises():
    tools = await _registered_tools()
    every = ",".join(t.name for t in tools)
    for kwargs in (
        {"toolsets": "content", "include": _LIST_TABLES, "exclude": None, "read_only": False},
        {"toolsets": None, "include": None, "exclude": every, "read_only": False},
        {"toolsets": None, "include": _DELETE_DOC, "exclude": None, "read_only": True},
    ):
        with pytest.raises(ToolSelectionError, match="no tools"):
            validate_tool_selection(tools, **kwargs)


async def test_validate_valid_selection_passes():
    validate_tool_selection(
        await _registered_tools(), "content", f"{_GET_DOC},{_LIST_TABLES}", None, read_only=True
    )


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["--tools", f"{_GET_DOC},bogus_tool"], "bogus_tool"),
        (["--exclude-tools", "other_bogus"], "other_bogus"),
        (["--toolsets", "content", "--tools", _LIST_TABLES], "no tools"),
        (["--read-only", "--tools", _DELETE_DOC], "no tools"),
    ],
)
def test_cli_bad_tool_selection_exits_2(argv, expected):
    with patch.dict("os.environ", {"CODA_API_TOKEN": "t"}, clear=False):
        result = CliRunner().invoke(main, argv)
    assert result.exit_code == 2
    assert expected in result.output
