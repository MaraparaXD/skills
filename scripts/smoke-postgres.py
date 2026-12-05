"""Verify PostgreSQL MCP Pro with the disposable Linux fixture and SDK v1."""
import asyncio
from datetime import timedelta
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    fixture = Path(__file__).resolve().with_name("postgres-fixture.sh")
    async with asyncio.timeout(90):
        async with stdio_client(StdioServerParameters(command="/bin/bash", args=[str(fixture)])) as streams:
            async with ClientSession(*streams, read_timeout_seconds=timedelta(seconds=55)) as session:
                await session.initialize()
                result = await session.call_tool("list_objects", {"schema_name": "public", "object_type": "table"})
                if result.isError or not any("fixture_items" in getattr(part, "text", "") for part in result.content):
                    raise RuntimeError("Fixture table not found through PostgreSQL MCP")
                print("PostgreSQL MCP listed the disposable table using restricted mode and a read-only role.")


if __name__ == "__main__":
    asyncio.run(main())
