"""Measure a deterministic context retrieval task without model calls."""
import argparse
import ast
import asyncio
import json
import os
import shutil
import time
from pathlib import Path
from types import SimpleNamespace

from mcp import Client, StdioServerParameters
from engineering_bridge import launch_spec


def payload(result):
    if result.is_error:
        raise RuntimeError("Integration call failed")
    return "\n".join(getattr(item, "text", "") for item in result.content)


async def benchmark(args):
    # Both arms recover the same public fixture symbol. The assisted arm also
    # retrieves reference material to make the extra workflow cost visible.
    started = time.perf_counter()
    text = (args.workspace / "fixture.py").read_text(encoding="utf-8")
    baseline_ok = any(node.name == "fixture_total" for node in ast.parse(text).body
                      if isinstance(node, ast.FunctionDef))
    baseline = {"seconds": round(time.perf_counter() - started, 6), "reads": 1,
                "mcp_calls": 0, "fixture_symbol_found": baseline_ok}
    if not baseline_ok:
        raise ValueError("The synthetic fixture does not contain fixture_total")

    ssh = StdioServerParameters(
        command=shutil.which("ssh.exe") or shutil.which("ssh"),
        args=["-T", "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
              "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=15",
              "-i", str(args.identity), args.ssh_target],
        env={k: os.environ[k] for k in ("PROGRAMDATA",) if k in os.environ},
    )
    steps = []
    started = time.perf_counter()
    cpu_start = time.process_time()

    async def step(name, server, requests, expected, legacy=True):
        start = time.perf_counter()
        responses = []
        async with asyncio.timeout(90):
            async with Client(server, mode="legacy" if legacy else "auto", read_timeout_seconds=75) as client:
                for tool, arguments in requests:
                    responses.append(payload(await client.call_tool(tool, arguments)))
        if not expected(responses):
            raise ValueError(f"{name} returned unexpected fixture data")
        steps.append({"integration": name, "seconds": round(time.perf_counter() - start, 3),
                      "mcp_calls": len(requests), "response_characters": sum(map(len, responses))})

    await step("hub", ssh, [
        ("search_skills", {"query": "backend"}),
        ("read_skill", {"skill_id": "backend-engineering"}),
    ], lambda rows: all("backend-engineering" in row for row in rows), legacy=False)
    for name, tool, arguments, marker in (
        ("serena", "get_symbols_overview", {"relative_path": "fixture.py"}, "fixture_total"),
        ("context7", "resolve-library-id", {"libraryName": "FastAPI", "query": "FastAPI public routing documentation"}, "fastapi"),
        ("pal", "version", {}, "9.8.2"),
    ):
        options = SimpleNamespace(integration=name, workspace=args.workspace)
        await step(name, launch_spec(options), [(tool, arguments)],
                   lambda rows, expected=marker: expected in rows[0].lower())
    return {
        "scope": "one synthetic symbol lookup plus reference retrieval, without model execution",
        "conventional": baseline,
        "assisted": {"seconds": round(time.perf_counter() - started, 3),
                     "driver_cpu_seconds": round(time.process_time() - cpu_start, 3),
                     "mcp_calls": sum(step["mcp_calls"] for step in steps),
                     "fixture_symbol_found": True, "steps": steps},
        "model_tokens": None,
        "provider_usage": None,
        "note": "Driver CPU excludes child processes and the VPS. PAL version is a diagnostic.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--identity", type=Path, required=True)
    parser.add_argument("--ssh-target", required=True)
    args = parser.parse_args()
    args.workspace = args.workspace.resolve(strict=True)
    print(json.dumps(asyncio.run(benchmark(args)), indent=2))
