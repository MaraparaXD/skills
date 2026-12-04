import json

from hub.catalog import ROOT, _profile

MAX_INTEGRATIONS = 20

def list_integrations(root=ROOT):
    _, _, allowed = _profile(root)
    rows = json.loads((root / "integrations.json").read_text(encoding="utf-8"))
    if (not isinstance(rows, list) or len(rows) > MAX_INTEGRATIONS or
            any(not isinstance(row, dict) or not isinstance(row.get("id"), str) for row in rows) or
            len({r["id"] for r in rows}) != len(rows)):
        raise ValueError("Integration registry is invalid")
    return [r for r in rows if r["id"] in allowed]
