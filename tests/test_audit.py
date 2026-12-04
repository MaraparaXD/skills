import os
import threading
import tempfile
import unittest
from pathlib import Path

import hub.server as server
from mcp.server.mcpserver.exceptions import ToolError


class AuditTests(unittest.TestCase):
    def test_audit_records_operation_without_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "audit.jsonl"
            previous = os.environ.get("ENGINEERING_HUB_AUDIT_LOG")
            os.environ["ENGINEERING_HUB_AUDIT_LOG"] = str(target)
            try:
                server._configure_audit()

                @server.audited("search_skills")
                def operation(query):
                    return query

                operation("private-search-term")
                server.audit.handlers[0].flush()
                line = target.read_text(encoding="utf-8")
                self.assertIn('"tool":"search_skills"', line)
                self.assertIn('"outcome":"ok"', line)
                self.assertNotIn("private-search-term", line)
            finally:
                for handler in server.audit.handlers:
                    handler.close()
                server.audit.handlers.clear()
                if previous is None:
                    os.environ.pop("ENGINEERING_HUB_AUDIT_LOG", None)
                else:
                    os.environ["ENGINEERING_HUB_AUDIT_LOG"] = previous

    def test_concurrent_tool_calls_are_bounded(self):
        original = server._tool_slots
        server._tool_slots = threading.BoundedSemaphore(1)
        entered = threading.Event()
        release = threading.Event()

        @server.audited("bounded-test")
        def operation():
            entered.set()
            release.wait(2)

        worker = threading.Thread(target=operation)
        try:
            worker.start()
            self.assertTrue(entered.wait(1))
            with self.assertRaisesRegex(ToolError, "concurrency limit"):
                operation()
        finally:
            release.set()
            worker.join(timeout=3)
            server._tool_slots = original


if __name__ == "__main__":
    unittest.main()
