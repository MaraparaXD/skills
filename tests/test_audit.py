import os
import tempfile
import unittest
from pathlib import Path

from hub.server import _configure_audit, audit, audited


class AuditTests(unittest.TestCase):
    def test_audit_records_operation_without_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "audit.jsonl"
            previous = os.environ.get("ENGINEERING_HUB_AUDIT_LOG")
            os.environ["ENGINEERING_HUB_AUDIT_LOG"] = str(target)
            try:
                _configure_audit()

                @audited("search_skills")
                def operation(query):
                    return query

                operation("private-search-term")
                audit.handlers[0].flush()
                line = target.read_text(encoding="utf-8")
                self.assertIn('"tool":"search_skills"', line)
                self.assertIn('"outcome":"ok"', line)
                self.assertNotIn("private-search-term", line)
            finally:
                for handler in audit.handlers:
                    handler.close()
                audit.handlers.clear()
                if previous is None:
                    os.environ.pop("ENGINEERING_HUB_AUDIT_LOG", None)
                else:
                    os.environ["ENGINEERING_HUB_AUDIT_LOG"] = previous


if __name__ == "__main__":
    unittest.main()
