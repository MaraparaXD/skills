# External integrations

Registry entries are metadata only. `list_integrations` reports only IDs in the active administrator profile and never launches or probes a subprocess. The default profile exposes none. All ten entries below are `prepared_not_installed`; none has been functionally validated by this repository. Keep integrations in each agent's local environment when they need project files, browser sessions, database access, terminal access, or agent authentication.

| Integration | Intended placement | Safe initial boundary |
|---|---|---|
| [Context7](https://context7.com/docs/resources/developer) | Local stdio client | `@upstash/context7-mcp`; optional key stays in local environment. |
| [Serena](https://github.com/oraios/serena) | Local stdio client | Limit to selected repository; start with read-oriented modes and review editing tools. |
| [PAL](https://github.com/BeehiveInnovations/pal-mcp-server) | Local stdio client | Provider credentials stay local; delegation and provider calls remain opt-in and may cost money. |
| [Playwright](https://github.com/microsoft/playwright-mcp) | Local stdio client | Isolated browser profile; do not enable arbitrary/unsafe browser-code tools. |
| [GitHub MCP](https://github.com/github/github-mcp-server) | Local stdio client | OAuth with least scopes; begin read-only and keep credentials in the agent client. |
| [Semgrep](https://github.com/semgrep/semgrep) | Local CLI | The standalone `semgrep/mcp` repository is archived; use the maintained CLI. No gateway command execution adapter is implemented. |
| [shadcn/ui](https://ui.shadcn.com/docs/mcp) | Local stdio client | Project-local registry and workspace; component installation edits files. |
| [Postgres MCP Pro](https://github.com/crystaldba/postgres-mcp) | Local stdio client | Disposable DB or read-only least-privilege account; never point at production in initial validation. |
| [Hugging Face MCP](https://huggingface.co/mcp) | Local agent remote-MCP config | Read-only files preset first; avoid job/compute presets and credentials in URLs. |
| [Promptfoo](https://www.promptfoo.dev/docs/integrations/mcp-server/) | Local stdio client | Local fixtures and no provider calls first; exclude result sharing and paid evaluations. |

The hub itself is deliberately a read-only catalog MCP. It does not proxy these servers or execute commands supplied by tools. For per-project access, an administrator selects a server-side `ENGINEERING_HUB_PROFILE`; the model cannot choose or change it through a tool argument. Client-side integrations remain separately controlled by the client configuration and project trust model.

## Client configuration templates

These templates are examples, not installed configurations. Replace `HOST`, `MCP_USER`, key path, and release path only after the dedicated account/forced-command design has been approved. They assume a future SSH forced command that accepts no client command payload and starts the MCP stdio entrypoint. The current server account policy allows only `tiago`, so the future dedicated account requires a reviewed `AllowUsers` amendment; nothing in this repository changes VPS SSH policy.

Codex `config.toml`:

```toml
[mcp_servers.engineering_skills_hub]
command = "ssh"
args = ["-i", "C:/Users/USER/.ssh/engineering_hub", "-o", "IdentitiesOnly=yes", "MCP_USER@HOST"]
startup_timeout_sec = 20
tool_timeout_sec = 30
```

Claude Code project `.mcp.json`:

```json
{
  "mcpServers": {
    "engineering-skills-hub": {
      "type": "stdio",
      "command": "ssh",
      "args": ["-i", "C:/Users/USER/.ssh/engineering_hub", "-o", "IdentitiesOnly=yes", "MCP_USER@HOST"]
    }
  }
}
```

Gemini CLI project `.gemini/settings.json`:

```json
{
  "mcpServers": {
    "engineering-skills-hub": {
      "command": "ssh",
      "args": ["-i", "C:/Users/USER/.ssh/engineering_hub", "-o", "IdentitiesOnly=yes", "MCP_USER@HOST"],
      "timeout": 30000,
      "trust": false,
      "includeTools": ["list_skills", "search_skills", "read_skill", "list_integrations", "get_hub_info"]
    }
  }
}
```

The local smoke test uses each CLI's isolated temporary configuration and only lists tools/reads the public curated catalog. It must not call paid providers or existing user servers. These templates still require validation against the installed client versions before use.

## MCP surface choice

The current protocol surface uses tools for bounded search/read/list operations because all three target clients expose and test tools consistently. Native resources could help clients browse static files but duplicate the catalog/read interface; native prompts would make skill injection less selective. Neither is added until a client-specific need is demonstrated. The registry's diagnostic is metadata and authorization visibility, not a health check; real integration diagnostics require a local adapter and isolated test fixture first.
