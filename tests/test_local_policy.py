import json
import unittest
from types import SimpleNamespace

from mcp.server.mcpserver.exceptions import ToolError

from hub.catalog import ROOT, catalog
from hub.integrations import registry
from scripts.engineering_bridge import ALLOWED, PAL_DISABLED, validate_call
from scripts.delegation_plan import prepare


class LocalPolicyTests(unittest.TestCase):
    def test_profiles_reference_only_known_curated_skills_and_integrations(self):
        data = json.loads((ROOT / "hub-policy.json").read_text(encoding="utf-8"))
        skills = {row["id"] for row in catalog() if row["status"] == "curated"}
        integrations = {row["id"] for row in registry()}
        self.assertEqual(len(integrations), 10)
        self.assertFalse(data["legacy_allowlist"])
        self.assertFalse(data["profiles"]["default"]["integration_allowlist"])
        for name, profile in data["profiles"].items():
            with self.subTest(name=name):
                self.assertLessEqual(set(profile["skill_allowlist"]), skills)
                self.assertLessEqual(set(profile["integration_allowlist"]), integrations)

    def test_pal_and_browser_do_not_expose_code_execution(self):
        self.assertEqual(ALLOWED["pal"], {"version", "listmodels"})
        self.assertIn("clink", PAL_DISABLED.split(","))
        options = SimpleNamespace(integration="playwright", browser_origin="http://127.0.0.1:49152")
        validate_call(options, "browser_navigate", {"url": options.browser_origin + "/test"})
        for tool, args in (
            ("browser_navigate", {"url": "https://example.com"}),
            ("browser_snapshot", {"filename": "../result.txt"}),
            ("browser_run_code_unsafe", {}),
        ):
            with self.subTest(tool=tool), self.assertRaises(ToolError):
                validate_call(options, tool, args)

    def test_rejects_unselected_repos_and_outside_paths(self):
        options = SimpleNamespace(integration="github", github_repo="MaraparaXD/skills")
        with self.assertRaises(ToolError):
            validate_call(options, "get_file_contents", {"owner": "another", "repo": "repo"})
        options = SimpleNamespace(integration="promptfoo", workspace=ROOT)
        with self.assertRaises(ToolError):
            validate_call(options, "validate_promptfoo_config", {"configPaths": ["../foo.yaml"]})

    def test_delegation_is_sequential_and_rejects_duplicate_providers(self):
        policy = json.loads((ROOT / "config/local/delegation.json").read_text(encoding="utf-8"))
        architecture = {"role": "architecture_review", "prompt": "Review fixture boundaries."}
        research = {"role": "research", "prompt": "Find relevant fixture references."}
        self.assertEqual([row["agent"] for row in prepare(policy, [architecture, research])],
                         ["claude", "gemini"])
        with self.assertRaises(ValueError):
            prepare(policy, [architecture, architecture])
        with self.assertRaises(ValueError):
            prepare(policy, [architecture | {"prompt": "x" * 4001}])


if __name__ == "__main__":
    unittest.main()
