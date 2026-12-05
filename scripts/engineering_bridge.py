"""Run one explicitly chosen integration on the developer machine."""
import argparse
import asyncio
import json
import logging
import os
import shutil
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from mcp import Client, StdioServerParameters
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / ".hub-local"
PAL_DISABLED = ",".join((
    "chat", "clink", "thinkdeep", "planner", "consensus", "codereview", "precommit",
    "debug", "secaudit", "docgen", "analyze", "refactor", "tracer", "testgen", "challenge", "apilookup",
))
ALLOWED = {
    "context7": {"resolve-library-id", "query-docs"},
    "serena": {"get_symbols_overview", "find_symbol", "find_referencing_symbols"},
    "pal": {"version", "listmodels"},
    "github": {"get_file_contents"},
    "playwright": {"browser_navigate", "browser_snapshot", "browser_close"},
    "shadcn": {"get_project_registries", "get_audit_checklist"},
    "postgres": {"list_schemas", "list_objects"},
    "huggingface": {"hub_repo_details"},
    "promptfoo": {"validate_promptfoo_config"},
}
MAX_ARGS = 4_096
MAX_OUTPUT = 12_000


def wsl_path(path):
    if path.drive:
        drive, tail = path.as_posix().split(":/", 1)
        return f"/mnt/{drive.lower()}/{tail}"
    return path.as_posix()


def launch_spec(options):
    name = options.integration
    workspace = options.workspace
    wsl_local = wsl_path(LOCAL)
    host_env = {k: os.environ[k] for k in ("PROGRAMDATA", "TEMP", "TMP") if k in os.environ}
    if sys.platform == "win32" and (LOCAL / "tmp").is_dir():
        host_env.update(TEMP=str(LOCAL / "tmp"), TMP=str(LOCAL / "tmp"))

    def stdio(exe, args):
        return StdioServerParameters(command=str(exe), args=args, cwd=str(workspace), env=host_env)

    def node(entry, *args):
        binary = shutil.which("node")
        path = LOCAL / "node" / "node_modules" / entry
        if not binary or not path.is_file():
            raise ValueError("Pinned npm package is missing. Run the local installer.")
        return stdio(binary, [str(path), *args])

    def wsl(exe, *args, variables=()):
        locations = {
            "pal": "pal-wsl/bin/pal-mcp-server",
            "serena": "serena-wsl/bin/serena",
            "postgres": "postgres-mcp-wsl/bin/postgres-mcp",
        }
        binary = shutil.which("wsl.exe")
        if not binary or not (LOCAL / locations[name]).is_file():
            raise ValueError("The WSL integration is missing. Run the local installer.")
        return stdio(binary, [
            "-d", "Ubuntu-22.04", "--cd", wsl_path(workspace), "--exec",
            "/bin/bash", wsl_path(ROOT / "scripts/wsl-integration.sh"),
            *variables, f"{wsl_local}/{exe}", *args,
        ])

    if name == "context7":
        return node("@upstash/context7-mcp/dist/index.js")
    if name == "shadcn":
        return node("shadcn/dist/index.js", "mcp")
    if name == "promptfoo":
        return node("promptfoo/dist/src/entrypoint.js", "mcp", "--transport", "stdio")
    if name == "playwright":
        return node("@playwright/mcp/cli.js", "--browser", "msedge", "--headless", "--isolated",
                    "--sandbox", "--allowed-origins", options.browser_origin)
    if name == "pal":
        return wsl("pal-wsl/bin/pal-mcp-server", variables=(
            f"DISABLED_TOOLS={PAL_DISABLED}", "PAL_MCP_FORCE_ENV_OVERRIDE=false", "LOG_LEVEL=WARNING",
            # PAL requires a provider setting even when only diagnostics are enabled.
            "CUSTOM_API_URL=http://127.0.0.1:1/v1", "CUSTOM_MODEL_NAME=diagnostics-only",
        ))
    if name == "serena":
        return wsl("serena-wsl/bin/serena", "start-mcp-server", "--project", wsl_path(workspace),
                   "--mode", "no-onboarding", "--mode", "no-memories", "--agent-interface", "tools",
                   "--enable-web-dashboard", "false",
                   "--enable-gui-log-window", "false", "--log-level", "ERROR",
                   variables=(f"SERENA_HOME={wsl_local}/serena-state",))
    if name == "github":
        binary = LOCAL / "github-mcp" / "github-mcp-server.exe"
        if not binary.is_file():
            raise ValueError("The verified GitHub executable is missing. Run the local installer.")
        return stdio(binary, ["stdio", "--read-only", "--tools", "get_file_contents",
                             "--oauth-scopes", "read:user"])
    if name == "postgres":
        return wsl("postgres-mcp-wsl/bin/postgres-mcp", "--access-mode=restricted", variables=(
            f"DATABASE_URI=postgresql://hub_reader@127.0.0.1:{options.database_port}/hub_fixture",
        ))
    if name == "huggingface":
        return "https://huggingface.co/mcp"
    raise ValueError("Integration has no MCP transport")


def validate_call(options, tool, arguments):
    name = options.integration
    if tool not in ALLOWED[name] or len(json.dumps(arguments)) > MAX_ARGS:
        raise ToolError("Tool or argument size is outside the local policy")
    if name == "github":
        repo = f'{arguments.get("owner", "")}/{arguments.get("repo", "")}'
        if repo.casefold() != options.github_repo.casefold():
            raise ToolError("Repository is outside the local policy")
    if name == "playwright":
        if tool == "browser_navigate":
            if set(arguments) != {"url"} or not isinstance(arguments["url"], str):
                raise ToolError("Browser navigation requires one URL")
            url = urlsplit(arguments["url"])
            if f"{url.scheme}://{url.netloc}" != options.browser_origin:
                raise ToolError("Browser origin is outside the local policy")
        elif arguments:
            raise ToolError("This browser tool does not accept arguments through the Bridge")
    if name == "promptfoo" and arguments:
        raise ToolError("The Bridge validates only the included local echo fixture")
    if name == "serena" and "relative_path" in arguments:
        value = arguments["relative_path"]
        if not isinstance(value, str):
            raise ToolError("Path must be a string")
        path = (options.workspace / value).resolve()
        if not path.is_relative_to(options.workspace) or path.name.lower().startswith(("minhavps", "minha vps", ".env")):
            raise ToolError("Path is outside the local policy")


def settings(options):
    command = [
        str(Path(__file__).resolve()), "serve", options.profile, options.integration,
        "--workspace", str(options.workspace), "--github-repo", options.github_repo,
        "--browser-origin", options.browser_origin, "--database-port", str(options.database_port),
    ]
    name = f"engineering-{options.integration}"
    entry = {"command": sys.executable, "args": command}
    if options.client == "codex":
        print(f"[mcp_servers.{name}]\ncommand = {json.dumps(sys.executable)}")
        print(f"args = {json.dumps(command)}\nstartup_timeout_sec = 60\ntool_timeout_sec = 100")
    else:
        if options.client == "gemini":
            entry.update(timeout=100_000, trust=False)
        else:
            entry["type"] = "stdio"
        print(json.dumps({"mcpServers": {name: entry}}, indent=2))


def make_server(options):
    client = None
    gate = asyncio.Lock()

    @asynccontextmanager
    async def lifespan(_):
        nonlocal client
        upstream = Client(launch_spec(options), mode="legacy", read_timeout_seconds=75)
        async with upstream:
            client = upstream
            yield {}
            client = None

    server = MCPServer("Engineering Hub Bridge", version="0.1.0", lifespan=lifespan, log_level="WARNING")

    @server.tool()
    async def list_local_tools() -> list[dict]:
        """List the tools enabled for this local integration, with their input schemas."""
        if gate.locked():
            raise ToolError("Local integration is busy")
        async with gate:
            tools = (await client.list_tools()).tools
            def schema(item):
                if options.integration == "promptfoo" or (
                    options.integration == "playwright" and item.name != "browser_navigate"
                ):
                    return {"type": "object", "properties": {}, "additionalProperties": False}
                return item.input_schema

            return [{"name": item.name, "input_schema": schema(item)}
                    for item in tools if item.name in ALLOWED[options.integration]]

    @server.tool()
    async def call_local_tool(tool: str, arguments: dict) -> dict:
        """Call one tool from this integration's local allowlist."""
        validate_call(options, tool, arguments)
        if options.integration == "promptfoo":
            arguments = {"configPaths": [str(ROOT / "config" / "local" / "promptfoo-echo.yaml")]}
        if gate.locked():
            raise ToolError("Local integration is busy")
        async with gate:
            try:
                result = await client.call_tool(tool, arguments)
            except Exception:
                raise ToolError("Local integration call failed") from None
            if result.is_error:
                raise ToolError("Local integration rejected the call. Check it directly if authorization is required.")
            texts = [part.text for part in result.content if part.type == "text"]
            output = "\n".join(texts)
            return {"text": output[:MAX_OUTPUT], "truncated": len(output) > MAX_OUTPUT}

    return server


async def diagnose(options):
    try:
        async with asyncio.timeout(90):
            async with Client(launch_spec(options), mode="legacy", read_timeout_seconds=75) as client:
                found = {tool.name for tool in (await client.list_tools()).tools}
                permitted = sorted(found & ALLOWED[options.integration])
        print(json.dumps({"integration": options.integration, "stage": "discovery", "permitted_tools": permitted}))
        return 0 if permitted else 1
    except Exception as error:
        print(json.dumps({"integration": options.integration, "stage": "unavailable", "error": type(error).__name__}))
        return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("serve", "diagnose", "render"))
    parser.add_argument("profile")
    parser.add_argument("integration", choices=sorted(ALLOWED))
    parser.add_argument("--workspace", type=Path, default=ROOT)
    parser.add_argument("--client", choices=("codex", "claude", "gemini"), default="claude")
    parser.add_argument("--github-repo", default="MaraparaXD/skills")
    parser.add_argument("--browser-origin", default="http://127.0.0.1:49152")
    parser.add_argument("--database-port", type=int, default=55432)
    options = parser.parse_args()
    options.workspace = options.workspace.resolve()
    policy = json.loads((ROOT / "hub-policy.json").read_text(encoding="utf-8"))
    scope = policy.get("profiles", {}).get(options.profile, {})
    if options.integration not in scope.get("integration_allowlist", []) or not options.workspace.is_dir():
        parser.error("Integration is outside the selected profile or the workspace is invalid")
    origin = urlsplit(options.browser_origin)
    if (origin.scheme != "http" or origin.hostname != "127.0.0.1" or not origin.port
            or origin.netloc != f"127.0.0.1:{origin.port}" or origin.path or origin.query or origin.fragment):
        parser.error("Browser origin must be an explicit HTTP loopback port")
    if not 1024 <= options.database_port <= 65535:
        parser.error("Database port is invalid")
    logging.getLogger("mcp").setLevel(logging.WARNING)
    if options.action == "diagnose":
        return asyncio.run(diagnose(options))
    if options.action == "render":
        settings(options)
        return 0
    make_server(options).run(transport="stdio")
    return 0


if __name__ == "__main__":
    sys.exit(main())
