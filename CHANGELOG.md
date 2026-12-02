# Changelog

## [0.17.0] - 2026-12-02

### Features
- feat(config): filter tools by name with MCP_TOOLS and MCP_EXCLUDE_TOOLS (44fdeb4)

### Chores
- chore(deps): bump cachetools to 8.0.4 (722702e)
- chore(fleet): template v1.6.3 (851b2df)


## [0.16.2] - 2026-11-30

### Bug Fixes
- fix: disable subscriptions/listen so capabilities match behaviour (27c6726)

### Chores
- chore(deps): weekly patch 2026-11-29 (bcc8f4e)


## [0.16.1] - 2026-11-23

### Features
- feat(release): list the GHCR image in the MCP registry (d3596c9)

### Tests
- test: compare badge host via urlparse in link check (ea0b82f)


## [0.16.0] - 2026-11-23

### Chores
- chore(fleet): template v1.6.2 (37db058)
- chore(deps): weekly patch 2026-11-22 (5e0af03)
- chore(deps): weekly patch 2026-11-15 (99114dd)


## [0.15.0] - 2026-11-10

### Features
- feat(http): /health route (cd0823b)
- feat(config): MCP_TOOLSETS (fd5bf07)

### Documentation
- docs: Claude Code plugin install (92bf30a)

### Chores
- chore(fleet): template v1.5.0 (2ecc97e)


## [0.14.0] - 2026-11-09

### Features
- feat: add server icon (registry and identity) (7c37487)
- feat: cache hints and server identity (499c44d)

### Bug Fixes
- fix(annotations): require approval on destructive tools (44aa471)
- fix(registry): title, websiteUrl and runtimeHint in server.json (8e68e66)

### Documentation
- docs: link contributing and security policy (a9cfdf6)

### Chores
- chore(fleet): template v1.4.1 (f1625d7)
- chore(fleet): template v1.4.0 (fd84b68)
- chore(deps): weekly patch 2026-11-08 (8e1f8ca)
- chore(deps): weekly patch 2026-11-06 (74a6a4e)


## [0.13.0] - 2026-11-06

### Features
- feat!: drop Python 3.10 (22d0145)

### Bug Fixes
- fix(deps): refresh uv.lock for security advisories (b622002)

### Chores
- chore(fleet): template v1.3.0 (25c5d90)

### Other
- ci: pin reusable workflows to v1.3.1 (11260a5)
- ci: test on Python 3.14; declare 3.14 support (308ddca)


## [0.12.5] - 2026-11-04

### Chores
- chore(deps): bump fastmcp to 4.1.2 and opentelemetry to 1.45.1 (87f0525)


## [0.12.4] - 2026-11-04

### Bug Fixes
- fix(deps): bump authlib, certifi and dnspython for open security advisories (85adec4)


## [0.12.3] - 2026-10-22

### Bug Fixes
- fix(transport): GET retries, timeout split, clean startup (R2) (9b29bec)

### Chores
- chore(fleet): template v1.1.1 (62c58a5)


## [0.12.2] - 2026-10-18

### Bug Fixes
- fix(ci): dispatch publish with RELEASE_PAT so reconcile's failure path fires (cae9159)
- fix(ci): dispatch-only publish.yml and wait for PyPI propagation (04df35f)

### Documentation
- docs: describe signed rebase + fast-forward landing in AGENTS.md (c1fcc77)

### Chores
- chore: adopt the vish288/.github Copier template (v1.1.0) (7264468)


## [0.12.1] - 2026-10-14

### Bug Fixes
- fix(ci): keep retry.sh stdout clean so captured ids aren't corrupted (dd4cc52)
- fix(ci): create the release draft by id, no list-lookup race (9366a75)

### Documentation
- docs(read-only): correct write-tool count to 20 and align review copy (7f5a8c8)
- docs(read-only): surface both run modes; add a non-root Dockerfile (e7790e6)

### Other
- ci: recoverable publish pipeline (split jobs, idempotent targets, reconcile) (1fe0f04)


### Notes
- Source distributions up to and including 0.12.0 accidentally bundled `mcp-publisher.tar.gz` (about 7.3 MB), the MCP Registry publisher binary that the publish workflow downloaded into the build tree before `uv build`. Wheels were never affected and `pip`/`uv` install the wheel, so there is no runtime impact and those versions are not yanked. The bundled file is a third-party build from modelcontextprotocol/registry (MIT, transitioning to Apache-2.0 per its LICENSE) and was redistributed without its licence text. From this release the build asserts that the sdist contains only tracked files.

## [0.12.0] - 2026-10-13

### Features
- feat(read-only): lock via MCP_READ_ONLY; hide write tools and prompts (529bb68)


## [0.11.0] - 2026-10-13

### Features
- feat(errors): treat unreachable API and bad input as expected failures (9fb4454)

### Tests
- test(errors): pin non-JSON 200 error path and success status literals (9b9c66b)
- test(suite): drop contract-duplicate .fn tests, dedupe guards (P8/P9, D4) (cd938b6)


## [0.10.0] - 2026-10-13

### Features
- feat!: send tool results as structuredContent objects and drop the placeholder outputSchema (b78a06d)

### Chores
- chore(tests): fix write-tool id labels, pin silent defaults, drop run_async warning (b101125)


## [0.9.0] - 2026-10-12

### Features
- feat: require a bearer token to expose HTTP transports off loopback (c5d0d80)
- feat: add coda_get_export_status to poll page exports (ac17317)
- feat!: report expected tool failures with isError (6a3b628)

### Bug Fixes
- fix: reject non-ASCII bearer tokens instead of 500ing; review polish (f4db04d)
- fix: coda_publish_doc no longer lists docs in the public gallery by default (9d6d9ba)
- fix: drop structuredContent from error results for strict MCP clients (7359db4)

### Chores
- chore: add pyright type checking (src, basic mode) (496946d)
- chore: gate releases on CI, sign release commits, pin mcp-publisher, deprecate token flags, cap deps (25cf9c9)


## [0.8.0] - 2026-10-10

### Bug Fixes
- fix: encode path segments, guard transport, correct pagination/docs (review 2026-10-06) (db30e4e)

### Documentation
- docs: list mcp-argocd in related servers and refresh counts (fc99fae)


## [0.7.4] - 2026-10-06


## [0.7.3] - 2026-10-06

### Documentation
- docs(resources): verify and correct shipped rules, guides and prompts (db92687)


## [0.7.2] - 2026-10-03

### Bug Fixes
- fix(deps): require fastmcp 4.0.10 for MCP 2026-07-28 (593bc34)

### Documentation
- docs: complete STE-100 pass; correct verification claims (eeb7616)
- docs: claim MCP 2026-07-28 support; AEO/SEO and STE-100 pass (082b29b)


## [0.7.1] - 2026-09-28

### Bug Fixes
- fix: close the closing-review findings on 0.7.0 (a4e02a2)

### Documentation
- docs: describe the derived Gemini settings accurately (d7441ce)


## [0.7.0] - 2026-09-27

### Features
- feat: remove coda_rate_limit_budget tool and RateLimitBudget tracker (068a669)

### Bug Fixes
- fix: housekeeping in client, config, and tool helpers (e57bc64)

### Refactoring
- refactor: shared parameter aliases and four mechanical cuts (e97f703)
- refactor: merge four single-purpose tool modules into servers/misc.py (972dfa3)

### Documentation
- docs: record the test-confidence and error-contract spec (f7fc038)

### Tests
- test: drop the eval pair that expected the removed budget tool (b40b738)

### Other
- build: drop the import the description change left unused, and format (21a22ac)
- build: source the Gemini description from server.json too (8a32de8)
- build: derive gemini-extension.json and llms.txt instead of hand-maintaining them (f1d12ba)
- deps: fastmcp 4.0.10 (417136c)


## [0.6.1] - 2026-09-27

### Refactoring
- refactor: discover server modules and drop the hand-kept file inventories (47b0e9a)


## [0.6.0] - 2026-09-26

### Features
- feat: report unexpected tool errors as MCP errors, not successful results (6534a25)


## [0.5.9] - 2026-09-25

### Tests
- test: pin every tool's wire request through the real server and gate coverage (e4d84dd)
- test: define _make_ctx once and drop the fixtures nothing used (bb6f600)

### Chores
- chore: gitignore the internal ticket tracker (bcaf56e)


## [0.5.8] - 2026-09-21

### Bug Fixes
- fix(ci): make link checks opt-in and run them weekly (9d584dc)


## [0.5.7] - 2026-09-20

### Bug Fixes
- fix: count the truncation notice before deciding the payload fits (86d6661)
- fix: reject dot path segments and truncate list responses by item (06ebe8d)


## [0.5.6] - 2026-09-20

### Bug Fixes
- fix(deps): bump click to clear PYSEC-2026-2132 (f96fdc0)


## [0.5.5] - 2026-09-20

### Bug Fixes
- fix(ci): changelog classified commits by whole message, not subject (1fc1a55)

### Chores
- chore(deps): bump anyio in the uv group across 1 directory (854b8e9)


## [0.5.4] - 2026-09-20

### Bug Fixes
- fix: shipped resources referenced a tool that does not exist (9d3fbad)

### Refactoring
- refactor: remove unused models package; consolidate GEMINI.md into AGENTS.md (d2d84eb)

### Tests
- fix: shipped resources referenced a tool that does not exist (9d3fbad)

### Chores
- chore: ignore local 1Password plugin state (93b54a8)


## [0.5.3] - 2026-08-22

### Chores
- chore(deps): bump cryptography in the uv group across 1 directory (799eb84)
- chore(deps): bump mcp in the uv group across 1 directory (a1ffeff)


## [0.5.2] - 2026-07-08

### Chores
- chore(ci): bump actions/checkout from 6 to 7 (aee921a)
- chore(deps): bump pydantic-settings in the uv group across 1 directory (fddca17)


## [0.5.1] - 2026-06-16

### Chores
- chore: sync server.json and gemini-extension.json with release version (90069b6)


## [0.5.0] - 2026-06-16

### Chores
- chore(deps): bump starlette from 0.52.1 to 1.3.1 (3a98793)
- chore(deps): bump python-multipart from 0.0.22 to 0.0.31 (5f5d4e0)
- chore(deps): bump authlib from 1.6.8 to 1.6.12 (70b8606)
- chore(deps): bump python-dotenv from 1.2.1 to 1.2.2 (b581657)
- chore(deps): bump fastmcp from 3.0.2 to 3.2.0 (37dc85c)
- chore(deps): bump pygments from 2.19.2 to 2.20.0 (27185a8)
- chore(deps): bump cryptography from 46.0.5 to 48.0.1 (e38a64b)
- chore(deps): bump pyjwt from 2.12.0 to 2.13.0 (56a8dbb)
- chore(ci): bump softprops/action-gh-release from 2 to 3 (a8e0e0a)
- chore(ci): bump codecov/codecov-action from 5 to 7 (b0bb342)
- chore(deps-dev): bump pytest from 9.0.2 to 9.0.3 (#33) (48e6c79)
- chore(deps): bump idna from 3.11 to 3.15 (#39) (f4ab522)
- chore(deps): bump pyjwt from 2.11.0 to 2.12.0 (#25) (b715a29)


## [0.4.14] - 2026-03-05

### Documentation
- docs: add Documentation Freshness rule to AGENTS.md (#24) (241fd00)


## [0.4.13] - 2026-03-03

### Features
- feat: add startup logging with package version and config summary (#23) (ca382e3)


## [0.4.12] - 2026-02-27

### Bug Fixes
- fix: align API payloads with Coda v1 OpenAPI spec (#21) (2803790)


## [0.4.11] - 2026-02-27

### Bug Fixes
- fix: shorten server.json description to <=100 chars for MCP Registry (#22) (c26d744)


## [0.4.10] - 2026-02-27

### Bug Fixes
- fix: correct broken MCP Registry URLs (#20) (f00f97e)


## [0.4.9] - 2026-02-27

### Chores
- chore: improve SEO and discoverability (#19) (9f23471)


## [0.4.8] - 2026-02-27

### Bug Fixes
- fix: harden resource/prompt loading and add URL support (#16) (d8e5973)


## [0.4.7] - 2026-02-27

### Features
- feat: add MCP Registry auto-publish on release (b8cd637)


## [0.4.6] - 2026-02-25

### Bug Fixes
- fix: update installation gateway URLs to SPA route (#15) (cfda2a2)


## [0.4.5] - 2026-02-25

### Chores
- chore(ci): bump astral-sh/setup-uv from 5 to 7 (#13) (c1faa3d)
- chore(ci): bump codecov/codecov-action from 4 to 5 (#14) (8bd3726)
- chore(ci): bump actions/checkout from 4 to 6 (#12) (779d1fe)
- chore: add Dependabot for Python deps and GitHub Actions (#11) (55328a2)


## [0.4.4] - 2026-02-24

### Features
- feat: add Gemini CLI extension manifest and context (#10) (005e1f4)


## [0.4.3] - 2026-02-24

### Features
- feat: support CODA_TOKEN and CODA_PAT env var aliases (#8) (8a70d1b)

### Documentation
- docs: sync README structure across MCP repos (#9) (8299d6b)


## [0.4.2] - 2026-02-24


## [0.4.0] - 2026-02-24

### Features
- Merge pull request #4 from vish288/feat/static-resources-and-prompts (9088eb2)
- feat: add 10 static knowledge resources and 5 MCP prompts (63a1379)
- feat: unified install gateway, annotation fix, test suite (#1) (b736eee)

### Bug Fixes
- fix: validate token is ASCII before passing to httpx (#6) (23f5b62)
- fix: disable FastMCP startup banner (#5) (92c988e)
- fix: DRY _load_file helper, string.Template for prompts, caching (629347e)

### Documentation
- docs: add release workflow and architecture details to AGENTS.md (#2) (03f04ab)

### Other


## 0.3.0 (unreleased)

### Added

- MCP Resources: `coda://docs` (static) and `coda://docs/{doc_id}/schema` (template)
- Rate limit budget tracker (`RateLimitBudget`) — sliding window counter for reads/writes
- `coda_rate_limit_budget` tool — check remaining API call budget before batch operations
- Evaluation XML with 10 QA pairs for tool selection validation
- Tests for resources and rate limit budget (165 total tests)

### Changed

- Tool count: 53 → 54 (added `coda_rate_limit_budget`)
- Client now tracks request budget per sliding window (100 reads/6s, 10 writes/6s)

## 0.2.0

### Added

- Pydantic response models in `models/` (base, docs, pages, tables, rows, formulas, permissions, folders)
- Unit tests for all 12 tool modules (permissions, publishing, folders, analytics, automations, formulas, controls, tables)
- Unit tests for Pydantic models
- `response_format` parameter (json/markdown) on `coda_list_docs` and `coda_list_rows`
- CHARACTER_LIMIT (25000) truncation on all responses
- `isError: true` flag in all error responses
- `openWorldHint: True` annotation on all 53 tools
- `_format_list_as_markdown` helper for readable list output

### Changed

- Test count: 87 → 155

## 0.1.0

Initial release.

### Tools (55)

- **Account** (3): whoami, resolve_browser_link, get_mutation_status
- **Docs** (5): list, get, create, update, delete
- **Pages** (8): list, get, create, update, delete, get_content, delete_content, export
- **Tables** (4): list_tables, get_table, list_columns, get_column
- **Rows** (7): list, get, insert (with upsert), update, delete, bulk_delete, push_button
- **Formulas** (2): list, get
- **Controls** (2): list, get
- **Permissions** (6): get_sharing_metadata, list, add, delete, search_principals, get_acl_settings
- **Publishing** (3): list_categories, publish, unpublish
- **Folders** (5): list, get, create, update, delete
- **Automations** (1): trigger
- **Analytics** (7): doc_analytics, doc_summary, page_analytics, pack_analytics, pack_summary, pack_formula_analytics, analytics_updated

### Features

- 3-layer RBAC: server read-only toggle, MCP annotations, Coda token scope
- Rate limit error surfacing with `retry_after` seconds
- Async mutation tracking via `coda_get_mutation_status`
- Curated JSON responses with pagination envelope
- stdio, SSE, and streamable-http transports
