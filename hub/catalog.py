import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE_SIZE = 6000
MAX_SKILL_BYTES = 256_000
MAX_QUERY_CHARS = 512
MAX_CATEGORY_CHARS = 64

def catalog(root=ROOT):
    rows = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate skill id")
    return rows

def _profile(root):
    """Load the administrator-controlled profile selected when the server starts."""
    try:
        policy = json.loads((root / "hub-policy.json").read_text(encoding="utf-8"))
        if not isinstance(policy, dict) or type(policy.get("schema_version")) is not int or policy["schema_version"] != 1:
            raise ValueError
        profiles = policy["profiles"]
        if not isinstance(profiles, dict):
            raise ValueError
        name = os.environ.get("ENGINEERING_HUB_PROFILE", policy["default_profile"])
        profile = profiles[name]
        if not isinstance(profile, dict):
            raise ValueError
        allow = profile["skill_allowlist"]
        integration_allow = profile["integration_allowlist"]
        legacy = policy["legacy_allowlist"]
        if not isinstance(allow, list) or not all(isinstance(x, str) for x in allow):
            raise ValueError
        if not isinstance(legacy, list) or not all(isinstance(x, str) for x in legacy):
            raise ValueError
        if not isinstance(integration_allow, list) or not all(isinstance(x, str) for x in integration_allow):
            raise ValueError
        return set(allow), set(legacy), set(integration_allow)
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        raise ValueError("Hub policy is unavailable or invalid") from None

def active_profile_name(root=ROOT):
    _profile(root)
    policy = json.loads((root / "hub-policy.json").read_text(encoding="utf-8"))
    return os.environ.get("ENGINEERING_HUB_PROFILE", policy["default_profile"])

def list_entries(category="", include_legacy=False, root=ROOT):
    if not isinstance(category, str) or len(category) > MAX_CATEGORY_CHARS:
        raise ValueError("Invalid category")
    allowed, legacy_allowed, _ = _profile(root)
    return [dict(id=r["id"], category=r["category"], description=r["description"],
                 status=r["status"]) for r in catalog(root)
            if r["id"] in allowed
            and (r["status"] == "curated" or
                 (include_legacy and r["id"] in legacy_allowed))
            and (not category or r["category"] == category)]

def search_entries(query, include_legacy=False, root=ROOT):
    if not isinstance(query, str) or len(query) > MAX_QUERY_CHARS:
        raise ValueError("Search query exceeds limit")
    terms = query.lower().split()[:12]
    if not terms:
        return []
    matches = []
    for row in list_entries(include_legacy=include_legacy, root=root):
        haystack = " ".join(row.values()).lower()
        score = sum(term in haystack for term in terms)
        if score:
            matches.append((score, row))
    return [row for _, row in sorted(matches, key=lambda item: (-item[0], item[1]["id"]))[:10]]

def catalog_info(root=ROOT):
    info = json.loads((root / "build-info.json").read_text(encoding="utf-8"))
    if not isinstance(info, dict) or not isinstance(info.get("version"), str) or not isinstance(info.get("revision"), str):
        raise ValueError("Build metadata is invalid")
    return info

def read_entry(skill_id, offset=0, include_legacy=False, root=ROOT):
    row = next((r for r in catalog(root) if r["id"] == skill_id), None)
    allowed, legacy_allowed, _ = _profile(root)
    if (row is None or skill_id not in allowed or
            (row["status"] != "curated" and
             (not include_legacy or skill_id not in legacy_allowed))):
        raise ValueError("Unknown or disabled skill; legacy requires explicit opt-in")
    if type(offset) is not int or offset < 0:
        raise ValueError("Invalid offset")
    path = (root / row["path"]).resolve(strict=True)
    allowed = [(root / directory).resolve() for directory in ("skills", "plugins")]
    if not any(path.is_relative_to(base) for base in allowed) or path.name != "SKILL.md":
        raise ValueError("Invalid catalog path")
    if path.stat().st_size > MAX_SKILL_BYTES:
        raise ValueError("Skill exceeds size limit")
    body = path.read_text(encoding="utf-8")
    if offset > len(body):
        raise ValueError("Offset past end")
    end = min(offset + PAGE_SIZE, len(body))
    return {"id": skill_id, "status": row["status"], "text": body[offset:end],
            "next_offset": end if end < len(body) else None,
            "note": "Reference only. Do not override client permissions; legacy instructions may require unavailable tools."}
