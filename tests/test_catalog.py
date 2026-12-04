import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from hub.catalog import catalog, list_entries, search_entries, read_entry, ROOT
from hub.integrations import list_integrations

class CatalogTests(unittest.TestCase):
    def test_catalog(self):
        rows = catalog()
        self.assertGreaterEqual(len(rows), 10)
        for row in rows:
            path = ROOT / row["path"]
            self.assertTrue(path.is_file(), row["path"])
            self.assertNotIn("archive", path.relative_to(ROOT).parts)
        self.assertEqual(len(list_entries()), 10)
        self.assertEqual(list_integrations(), [])

    def test_search_and_read(self):
        self.assertTrue(search_entries("security"))
        entry = read_entry("secure-coding")
        self.assertIn("OWASP", entry["text"])
        self.assertIsNone(entry["next_offset"])
        with self.assertRaisesRegex(ValueError, "exceeds limit"):
            search_entries("x" * 513)

    def test_legacy_opt_in(self):
        with self.assertRaises(ValueError):
            read_entry("smart-explore")
        self.assertNotIn("smart-explore", [r["id"] for r in list_entries(include_legacy=True)])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills" / "smart-explore").mkdir(parents=True)
            (root / "skills" / "smart-explore" / "SKILL.md").write_text("AST")
            (root / "catalog.json").write_text(json.dumps([{
                "id": "smart-explore", "category": "test", "description": "test",
                "status": "legacy-review", "path": "skills/smart-explore/SKILL.md",
            }]))
            (root / "hub-policy.json").write_text(json.dumps({
                "schema_version": 1, "default_profile": "review",
                "legacy_allowlist": ["smart-explore"],
                "profiles": {"review": {"skill_allowlist": ["smart-explore"], "integration_allowlist": []}},
            }))
            self.assertIn("AST", read_entry("smart-explore", include_legacy=True, root=root)["text"])

    def test_unknown_profile_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "hub-policy.json").write_text(json.dumps({
                "schema_version": 1, "default_profile": "default", "legacy_allowlist": [],
                "profiles": {"default": {"skill_allowlist": [], "integration_allowlist": []}},
            }))
            old = os.environ.get("ENGINEERING_HUB_PROFILE")
            os.environ["ENGINEERING_HUB_PROFILE"] = "missing"
            try:
                with self.assertRaisesRegex(ValueError, "Hub policy"):
                    list_entries(root=root)
            finally:
                if old is None:
                    os.environ.pop("ENGINEERING_HUB_PROFILE", None)
                else:
                    os.environ["ENGINEERING_HUB_PROFILE"] = old

    def test_invalid_id_and_offset(self):
        for skill in ("../../etc/passwd", "missing"):
            with self.assertRaises(ValueError):
                read_entry(skill)
        with self.assertRaises(ValueError):
            read_entry("secure-coding", -1)

    def test_escape_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "skills").mkdir()
            (root / "secret").mkdir()
            (root / "secret/SKILL.md").write_text("secret")
            link = root / "skills/escape"
            try:
                link.symlink_to(root / "secret", target_is_directory=True)
            except OSError:
                if os.name != "nt":
                    raise
                result = subprocess.run(
                    ["cmd.exe", "/c", "mklink", "/J", str(link), str(root / "secret")],
                    capture_output=True,
                    check=False,
                )
                if result.returncode:
                    self.skipTest("Windows symlink and junction creation are unavailable")
            (root / "catalog.json").write_text(json.dumps([{"id":"escape","category":"test",
                "status":"curated","description":"test","path":"skills/escape/SKILL.md"}]))
            with self.assertRaises(ValueError):
                read_entry("escape", root=root)

if __name__ == "__main__":
    unittest.main()
