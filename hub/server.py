import json
import logging
import os
import threading
import time
from functools import wraps

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from hub.catalog import list_entries, search_entries, read_entry, catalog_info, active_profile_name, PAGE_SIZE, MAX_SKILL_BYTES
from hub.integrations import list_integrations as get_integrations

mcp = MCPServer("Engineering Skills Hub")
audit = logging.getLogger("engineering_skills_hub.audit")
audit.addHandler(logging.NullHandler())
audit.propagate = False
MAX_CONCURRENT_TOOL_CALLS = 8
_tool_slots = threading.BoundedSemaphore(MAX_CONCURRENT_TOOL_CALLS)

def _configure_audit():
    target = os.environ.get("ENGINEERING_HUB_AUDIT_LOG")
    if not target:
        return
    previous_umask = os.umask(0o077)
    try:
        handler = logging.FileHandler(target, mode="a", encoding="utf-8")
    finally:
        os.umask(previous_umask)
    handler.setFormatter(logging.Formatter("%(message)s"))
    audit.handlers.clear()
    audit.addHandler(handler)
    audit.setLevel(logging.INFO)
    audit.propagate = False

def audited(name):
    def decorate(function):
        @wraps(function)
        def wrapped(*args, **kwargs):
            started = time.monotonic()
            outcome = "ok"
            acquired = False
            try:
                acquired = _tool_slots.acquire(blocking=False)
                if not acquired:
                    outcome = "busy"
                    raise ToolError("Hub concurrency limit reached")
                return function(*args, **kwargs)
            except Exception:
                if outcome == "ok":
                    outcome = "error"
                raise
            finally:
                if acquired:
                    _tool_slots.release()
                event = {"event": "tool_call", "tool": name, "outcome": outcome,
                         "duration_ms": round((time.monotonic() - started) * 1000)}
                audit.info(json.dumps(event, separators=(",", ":")))
        return wrapped
    return decorate

@mcp.tool()
@audited("list_skills")
def list_skills(category: str = "", include_legacy: bool = False) -> list[dict]:
    """List skills allowed by the administrator-selected hub profile."""
    try:
        return list_entries(category, include_legacy)
    except ValueError as exc:
        raise ToolError(str(exc)) from None

@mcp.tool()
@audited("search_skills")
def search_skills(query: str, include_legacy: bool = False) -> list[dict]:
    """Find profile-authorized playbooks; return at most ten metadata records."""
    try:
        return search_entries(query, include_legacy)
    except ValueError as exc:
        raise ToolError(str(exc)) from None

@mcp.tool()
@audited("read_skill")
def read_skill(skill_id: str, offset: int = 0, include_legacy: bool = False) -> dict:
    """Read one explicitly selected playbook in bounded chunks. No commands are executed."""
    try:
        return read_entry(skill_id, offset, include_legacy)
    except ValueError as exc:
        raise ToolError(str(exc)) from None
    except (OSError, UnicodeError):
        raise ToolError("Unable to read skill content") from None

@mcp.tool()
@audited("list_integrations")
def list_integrations() -> list[dict]:
    """Report profile-authorized integrations; does not connect to them."""
    try:
        return get_integrations()
    except (ValueError, OSError, UnicodeError):
        raise ToolError("Unable to read integration registry") from None

@mcp.tool()
@audited("get_hub_info")
def get_hub_info() -> dict:
    """Report non-sensitive catalog and response-limit metadata."""
    try:
        version = catalog_info()
        profile = active_profile_name()
        enabled_integrations = len(get_integrations())
    except (ValueError, OSError, UnicodeError):
        raise ToolError("Unable to read build metadata") from None
    return {**version, "profile": profile, "enabled_integrations": enabled_integrations,
            "page_size_chars": PAGE_SIZE, "max_skill_bytes": MAX_SKILL_BYTES,
            "max_search_results": 10, "max_concurrent_tool_calls": MAX_CONCURRENT_TOOL_CALLS}

_configure_audit()

if __name__ == "__main__":
    mcp.run(transport="stdio")
