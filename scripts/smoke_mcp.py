"""Exercise the Hub over stdio, locally or through a supplied launcher."""
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parent.parent

def check(condition, message):
    if not condition:
        raise RuntimeError(message)


async def smoke(params):
    async with Client(params) as client:
        tools = await client.list_tools()
        expected = {"list_skills", "search_skills", "read_skill", "list_integrations", "get_hub_info"}
        check({tool.name for tool in tools.tools} == expected, "Unexpected MCP tool set")
        listed = await client.call_tool("list_skills", {})
        check(not listed.is_error and len(listed.structured_content["result"]) == 10,
              "Curated catalog smoke test failed")
        found = await client.call_tool("search_skills", {"query": "backend"})
        check(not found.is_error and any(
            row["id"] == "backend-engineering" for row in found.structured_content["result"]
        ), "Catalog search smoke test failed")
        result = await client.call_tool("read_skill", {"skill_id": "backend-engineering"})
        check(not result.is_error and json.loads(result.content[0].text)["id"] == "backend-engineering",
              "Skill read smoke test failed")
        integrations = await client.call_tool("list_integrations", {})
        check(not integrations.is_error and integrations.structured_content["result"] == [],
              "Default integration allowlist smoke test failed")
        result = await client.call_tool("get_hub_info", {})
        check(not result.is_error, "Hub information smoke test failed")
        info = json.loads(result.content[0].text)
        check(info["profile"] == "default" and bool(info["revision"]), "Unexpected profile or revision")
        denied = await client.call_tool("list_skills", {"include_legacy": True})
        check(not denied.is_error and len(denied.structured_content["result"]) == 10,
              "Disabled legacy skills appeared in the catalog")
        print(f"MCP {client.protocol_version} revision={info['revision']} — five tools passed")


async def main():
    launcher = sys.argv[1:]
    if launcher[:1] == ["--"]:
        launcher = launcher[1:]
    command, *args = launcher or [sys.executable, "-m", "hub.server"]
    env = {}
    if sys.platform == "win32" and "PROGRAMDATA" in os.environ:
        # Windows OpenSSH needs this system path. The SDK's default env omits it.
        env["PROGRAMDATA"] = os.environ["PROGRAMDATA"]
    params = StdioServerParameters(command=command, args=args, cwd=str(ROOT), env=env)
    async with asyncio.timeout(45):
        await smoke(params)

if __name__ == "__main__":
    asyncio.run(main())
