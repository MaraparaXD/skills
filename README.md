# Engineering Skills Hub MCP

Personal skill catalog and read-only MCP server for engineering agents. Original third-party skill folders retain their contents and licenses; new playbooks are in `skills/`. The optional Claude marketplace remains available under `plugins/`.

## Structure
- `skills/frontend`, `skills/engineering`, `skills/ai`, `skills/security`, `skills/devops`, `skills/orchestration`, `skills/knowledge`: categorized skills.
- `plugins/`: optional Claude design marketplace bundles.
- `archive/`: removed from the active catalog; historical content only. Do not install automatically.
- `catalog.json`: inventory and provenance status for skills.
- `hub-policy.json`: administrator-owned profiles, skill allowlists, and integration allowlists. The default profile exposes only the ten curated skills; legacy opt-in is additionally gated by a global legacy allowlist.
- `hub/`: bounded, read-only MCP catalog and metadata registry.
- `docs/DEPLOYMENT.md`: VPS installation and client examples.
- `docs/INTEGRATIONS.md`: local/remote tooling roadmap.
- `docs/SKILL_AUDIT.md`: per-skill review, compatibility, and license-provenance findings.
- `docs/CLIENT_VALIDATION.md`: current CLI compatibility and isolated-check results.
- `docs/LOCAL_ECOSYSTEM.md`: project profiles, pinned local tools, Bridge and validation.

The server exposes `list_skills`, `search_skills`, `read_skill`, `list_integrations` and `get_hub_info`. It does not execute skills, commands, model calls or other MCPs. `include_legacy=true` cannot bypass administrator allowlists. Clients use returned skill text as optional reference material within their own permission boundary. No model API keys are required.

## Run locally
```sh
uv sync --locked
uv run --locked python -m unittest discover -s tests -v
uv run --locked python -m hub.server
```
The last command uses MCP stdio. Configure a client to launch it. See the deployment guide for the SSH transport.

## Checks

```sh
uv lock --check
uv run --locked python -m unittest discover -s tests -v
```

GitHub Actions runs the same suite on Windows and Linux with Python 3.13 and 3.14.

## Claude plugin compatibility
`/plugin marketplace add MaraparaXD/skills` then install the desired plugin from `local-design-skillstack`. Existing standalone skill install paths have changed; use an explicitly selected skill folder under `skills/`, not a recursive copy of the entire repo. Marketplace behavior must be verified before merging.

## License
Original third-party licenses/attributions remain in their source folders where supplied. Check each upstream license before redistribution. No blanket license asserted over imported content.
