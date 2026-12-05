# Client validation

## Local ecosystem follow-up, 2026-12-05

The remote smoke again called all five Hub tools against production revision `2e8cbcb`. Claude Code reported both the remote Hub and the local Context7 Bridge as connected. Context7 is registered in Codex, Claude Code and Gemini CLI. An SDK client exercised the Bridge's public documentation lookup and confirmed that it rejects calls outside the allowlist. Gemini's direct check still needs the workspace trust decision and any login it prompts for.

## Remote Compose deployment, 2026-12-05

The independent MCP SDK smoke completed all five tool calls through Windows OpenSSH and the restricted SSH key against deployed revision `2e8cbcbbe94cf3bd89238052963e344fefcf7e77`. A command supplied with the same key was rejected. On Windows, the smoke passes the OS path in `PROGRAMDATA` because the MCP SDK's default child environment omits it and Windows OpenSSH needs it.

| Client | Registration | Verification |
|---|---|---|
| Codex CLI `0.174.0-alpha.17` | User configuration | Its app server discovered the five tools using a named MCP discovery request. |
| Claude Code `2.1.305` | Local scope for this project | `claude mcp get engineering-skills-hub` reported Connected. |
| Gemini CLI `0.72.0` | User configuration with an explicit tool list | The isolated check showed the server disabled by workspace trust. Trust approval and an authenticated-user check are pending. |

## Earlier local validation

Checked 2026-12-04 on the Windows development host. Existing user configuration and authentication were not edited.

| Client | Installed version | Result |
|---|---|---|
| Codex CLI | `0.173.0-alpha.4.1` (bundled in the VS Code extension) | Added the local stdio server to a temporary `CODEX_HOME`; `codex mcp list` showed it enabled. This command does not perform a protocol handshake, so this is configuration validation only. |
| Claude Code | `2.1.305` | Project-scoped config was created in a temporary project and isolated `CLAUDE_CONFIG_DIR`; `claude mcp list` detected the server as pending approval. It was not approved, so this did not establish a connection. |
| Gemini CLI | `0.72.0` | Installed globally from the official npm package, without permitting the optional `@github/keytar` install script. `gemini --version` works. `gemini mcp list` required provider authentication and attempted a model request; the isolated non-credential smoke key was rejected, and the MCP connection was not tested. No real credential was used. |

The Codex package registry exposed stable `@openai/codex` version `0.174.0` during this check. The installed alpha binary is bundled with the editor extension, and replacing it would change the user's tool installation. No replacement or downgrade was performed. If a stable CLI is desired, install it side-by-side in a separate user-local path and verify auth, sandbox, and MCP compatibility before changing PATH.

One initial Claude health-list attempt unexpectedly consulted the ordinary user-level MCP registrations despite temporary command flags and made read-only health probes against those configured servers. No configuration was changed. After discovering official `CLAUDE_CONFIG_DIR` isolation, all further Claude checks used a temporary config directory and temporary project. Do not use `claude mcp list` without `CLAUDE_CONFIG_DIR` when isolation is required.

## Protocol evidence

The project's MCP v2 client performed a real stdio initialize, tool discovery, and tool calls against the hub. A temporary MCP v1.30.0 client also discovered and called the v2 server successfully during compatibility evaluation. The client-specific CLI limits above are separate from this protocol-level validation. No remote VPS client connection has been tested.

Official client references: [Codex MCP](https://developers.openai.com/codex/mcp/), [Claude Code MCP](https://code.claude.com/docs/en/mcp), [Claude settings isolation](https://code.claude.com/docs/en/settings), [Gemini CLI MCP](https://geminicli.com/docs/tools/mcp-server/), [Gemini installation](https://geminicli.com/docs/get-started/installation/), and [Codex CLI releases](https://github.com/openai/codex/releases).
