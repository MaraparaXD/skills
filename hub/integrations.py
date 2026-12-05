import json

from hub.catalog import ROOT, _profile

MAX_INTEGRATIONS = 20

def registry(root=ROOT):
    data = json.loads((root / "integrations.json").read_text(encoding="utf-8"))
    if isinstance(data, dict):
        if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
            raise ValueError("Integration registry schema is unsupported")
        rows = data.get("integrations")
    else:
        rows = data
    if (not isinstance(rows, list) or len(rows) > MAX_INTEGRATIONS or
            any(not isinstance(row, dict) or not isinstance(row.get("id"), str) for row in rows) or
            len({r["id"] for r in rows}) != len(rows)):
        raise ValueError("Integration registry is invalid")
    return rows


def list_integrations(root=ROOT):
    _, _, allowed = _profile(root)
    rows = registry(root)
    return [r for r in rows if r["id"] in allowed]
