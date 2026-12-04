"""Local, non-networking MCP stdio smoke test for a staged release."""
import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parent.parent

async def main():
    params = StdioServerParameters(command=sys.executable, args=["-m", "hub.server"], cwd=str(ROOT))
    async with Client(params) as client:
        tools = await client.list_tools()
        expected = {"list_skills", "search_skills", "read_skill", "list_integrations", "get_hub_info"}
        if {tool.name for tool in tools.tools} != expected:
            raise RuntimeError("Unexpected MCP tool set")
        listed = await client.call_tool("list_skills", {})
        if listed.is_error or len(listed.structured_content["result"]) != 10:
            raise RuntimeError("Curated catalog smoke test failed")
        result = await client.call_tool("read_skill", {"skill_id": "backend-engineering"})
        if result.is_error or json.loads(result.content[0].text)["id"] != "backend-engineering":
            raise RuntimeError("Skill read smoke test failed")
        denied = await client.call_tool("read_skill", {"skill_id": "smart-explore"})
        if not denied.is_error:
            raise RuntimeError("Disabled legacy skill was exposed")

if __name__ == "__main__":
    asyncio.run(main())
