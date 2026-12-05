# Local engineering ecosystem

The existing production release `2e8cbcb` continues to serve skills over restricted SSH. Profiles and the Bridge in this branch run locally. The default Hub profile still exposes ten curated packs and an empty integration list.

## Client setup

The repository's `AGENTS.md` directs the agent to search for one relevant skill and read only the portion it needs. Claude Code and Gemini CLI import the same instructions through their project files. Keep the remote Hub registration and merge only the additional tools needed for the current project.

```powershell
uv sync --locked --python 3.13
uv run --locked python scripts/engineering_bridge.py render orchestrator context7 --client codex
uv run --locked python scripts/engineering_bridge.py render backend serena --client claude
uv run --locked python scripts/engineering_bridge.py render ai huggingface --client gemini
```

The renderer emits one client entry at a time. The Bridge launches that integration on the developer machine. It advertises only `list_local_tools` and `call_local_tool`, filters discovery and calls against its fixed tool list, permits one call at a time, caps payload size, and connects to the project selected in the registration. Use the agent's normal approvals when applying a recommendation. Browser navigation is scoped to an explicit HTTP loopback origin, GitHub reads to an explicit repository, and PostgreSQL to the disposable reader on a specified loopback port. Promptfoo validates the included echo configuration through the Bridge. To evaluate another project configuration, inspect it and use the CLI with normal approvals. Semgrep is available as a WSL CLI.

### Profiles

| Profile | Skill focus | Local integrations eligible for opt-in |
|---|---|---|
| `full-stack` | Backend, database, secure coding and automated tests | Context7, Serena, GitHub, Playwright, shadcn, Postgres |
| `backend` | Backend, database and tests | Context7, Serena, GitHub, Postgres |
| `frontend` | Tests, secure coding and context selection | Context7, Serena, Playwright, shadcn |
| `ai` | AI engineering, AI security and tests | Context7, Hugging Face, Promptfoo |
| `computer-vision` | Vision, AI engineering and tests | Hugging Face, Context7, Promptfoo |
| `security` | Secure coding, AI security and delivery | Semgrep, GitHub, Serena |
| `devsecops` | Delivery, secure coding and tests | Semgrep, GitHub, Context7 |
| `database` | Database, backend and secure coding | Postgres, Serena, Context7 |
| `orchestrator` | Delegation, selective context and tests | PAL, Serena, Context7, GitHub |

The legacy approval entries from the existing audit were checked for activation. The imported frontend references declare licenses but lack verified upstream attribution in this checkout. The new profiles use the curated material pending provenance verification.

## Install and diagnose

`scripts/install-local.ps1 -Integration` supports `node`, `pal`, `serena`, `github`, `postgres` and `semgrep`. It uses the npm lockfile, separate locked WSL environments and the verified SHA-256 for the Windows x64 GitHub binary. It installs tools under the ignored `.hub-local` directory except for Semgrep's WSL user tool. The Ubuntu 22.04 WSL distribution needs uv and Python 3.13. The PostgreSQL fixture installer extracts signed Ubuntu packages without registering a system service.

```powershell
.scriptsinstall-local.ps1 -Integration node
.scriptsinstall-local.ps1 -Integration serena
uv run --locked python scripts/create-local-fixture.py
uv run --locked python scripts/engineering_bridge.py diagnose orchestrator serena --workspace .hub-local/fixture
```

Discovery and a verified tool call are separate results. The diagnostic command reports only the tools visible through policy. The fixture creator uses a fresh directory so it cannot replace an existing fixture.

## Validation on December 5, 2026

| Integration | Version | What was exercised |
|---|---|---|
| PAL | 9.8.2 | The WSL server returned `version` and exposed only `version` and `listmodels`. Its isolated SDK pins MCP 1.30.0 because the release uses the older API. A loopback placeholder meets the startup requirement without enabling model tools. |
| Serena | 2.1.0 | WSL Python language server located `fixture_total` with `get_symbols_overview`. Windows blocked the native executable with App Control. |
| Context7 | 4.9.4 | Anonymous public FastAPI lookup succeeded directly and via the bridge. The installed Windows Node runtime emitted a libuv assertion on teardown after returning valid results. |
| GitHub MCP | 2.3.0 | Official Windows binary and SHA-256 checked. Discovery returned only `get_file_contents` with server read-only mode. Authenticated read awaits OAuth completion. |
| Semgrep CE | 1.180.0 | Local WSL scan with telemetry disabled ran one fixture rule and produced one expected finding. Windows App Control blocked the native engine. |
| Playwright MCP | 0.0.86 | Isolated, headless Edge with the browser sandbox enabled navigated to a disposable loopback page and found its title. |
| shadcn/ui MCP | 4.24.1 | `get_project_registries` read the synthetic project's configuration. |
| PostgreSQL MCP Pro | 0.3.0 at `03c9b316` | `list_objects` found the expected table in an ephemeral PostgreSQL 14.24 cluster using a read-only login and restricted mode. The published package's pglast pin could not be resolved, so the tested build uses the official revision that fixes it. |
| Hugging Face MCP | Managed endpoint | Anonymous `hub_repo_details` returned metadata for the public DistilBERT model. |
| Promptfoo | 0.127.0 | MCP validated the fixture, and the CLI passed a single `echo` evaluation locally. |

References: [PAL settings](https://github.com/BeehiveInnovations/pal-mcp-server/blob/v9.8.2/docs/configuration.md), [Serena client](https://oraios.github.io/serena/02-usage/030_clients.html), [Context7](https://context7.com/docs/resources/developer), [GitHub OAuth](https://github.com/github/github-mcp-server/blob/main/docs/oauth-login.md), [Semgrep](https://docs.semgrep.dev/getting-started/quickstart), [Playwright MCP](https://github.com/microsoft/playwright-mcp), [shadcn/ui](https://ui.shadcn.com/docs/mcp), [PostgreSQL MCP](https://github.com/crystaldba/postgres-mcp), [Hugging Face](https://huggingface.co/docs/hub/agents-mcp), and [Promptfoo](https://www.promptfoo.dev/docs/integrations/mcp-server/).

## Delegation policy and measurement

The configurable plan assigns coordination to Codex, architecture and security review to Claude Code, and research and test review to Gemini CLI. `scripts/delegation_plan.py` validates review packets with at most two distinct workers, one at a time, bounded input and output and explicit operator approval. It prepares packets for human dispatch. Workers receive synthetic or approved excerpts and report evidence. If a future task authorizes edits, assign distinct Git worktrees before dispatch. The PAL presets relax client approvals, so `clink` remains disabled until a constrained configuration can be tested with the approved allowances.

`scripts/benchmark-local.py` ran a deterministic lookup without models. The conventional arm found the symbol by reading one file in 0.000432 s. The assisted arm found the same symbol and collected extra references in 66.792 s and five MCP calls. Cold steps took 12.546 s for the remote Hub, 32.848 s for Serena, 2.950 s for Context7 and 18.436 s for PAL diagnostics. The driver used 0.203 CPU seconds, excluding other processes and the VPS. The arms performed different amounts of work, so this measures workflow overhead only. Provider usage, token counts, implementation quality and end-to-end multiagent performance remain unmeasured.
