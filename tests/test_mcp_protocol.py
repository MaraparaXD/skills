import asyncio
import json
import sys
import unittest

from mcp import Client, StdioServerParameters

from hub.catalog import ROOT


class McpProtocolTests(unittest.TestCase):
    def test_stdio_discovery_and_calls(self):
        async def exercise():
            server = StdioServerParameters(
                command=sys.executable,
                args=["-m", "hub.server"],
                cwd=str(ROOT),
            )
            async with Client(server) as client:
                self.assertEqual(client.protocol_version, "2026-07-28")
                tools = await client.list_tools()
                self.assertEqual(
                    {tool.name for tool in tools.tools},
                    {"list_skills", "search_skills", "read_skill", "list_integrations", "get_hub_info"},
                )

                listed = await client.call_tool("list_skills", {})
                self.assertFalse(listed.is_error)
                skills = listed.structured_content["result"]
                self.assertEqual(len(skills), 10)

                integrations = await client.call_tool("list_integrations", {})
                self.assertFalse(integrations.is_error)
                self.assertEqual(integrations.structured_content["result"], [])

                info = await client.call_tool("get_hub_info", {})
                self.assertFalse(info.is_error)
                self.assertEqual(json.loads(info.content[0].text)["revision"], "working-tree")

                read = await client.call_tool(
                    "read_skill", {"skill_id": "backend-engineering"}
                )
                self.assertFalse(read.is_error)
                self.assertEqual(
                    json.loads(read.content[0].text)["id"], "backend-engineering"
                )

                disabled = await client.call_tool(
                    "read_skill", {"skill_id": "smart-explore"}
                )
                self.assertTrue(disabled.is_error)

        asyncio.run(exercise())


if __name__ == "__main__":
    unittest.main()
