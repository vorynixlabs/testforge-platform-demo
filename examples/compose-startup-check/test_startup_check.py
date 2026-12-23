import subprocess
import sys
import unittest
from pathlib import Path

from startup_check import evaluate, read_rows

DIRECTORY = Path(__file__).resolve().parent


class ComposeStartupCheckTest(unittest.TestCase):
    def test_accepts_healthy_array(self):
        rows = read_rows((DIRECTORY / "healthy.json").read_text())
        self.assertIsNone(evaluate(rows, "catalog-db"))

    def test_rejects_starting_service_in_ndjson(self):
        rows = read_rows((DIRECTORY / "starting.ndjson").read_text())
        self.assertEqual(evaluate(rows, "catalog-db"), "container is not healthy")

    def test_missing_service_fails(self):
        self.assertEqual(evaluate(read_rows(""), "catalog-db"), "service is missing")

    def test_rejects_duplicate_containers(self):
        rows = read_rows('[{"Service":"catalog-db"},{"Service":"catalog-db"}]')
        self.assertEqual(evaluate(rows, "catalog-db"), "expected exactly one container")

    def test_rejects_stopped_container_and_missing_health(self):
        stopped = read_rows('{"Service":"catalog-db","State":"exited","Health":"healthy"}')
        running = read_rows('{"Service":"catalog-db","State":"running"}')
        self.assertEqual(evaluate(stopped, "catalog-db"), "container is not running")
        self.assertEqual(evaluate(running, "catalog-db"), "container is not healthy")

    def test_rejects_invalid_input_without_printing_it(self):
        for data in ("unexpected raw payload", '[{"Service":42}]'):
            result = self.run_check(data)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stderr, "ERROR: expected valid Docker Compose status JSON\n")

    def test_command_exit_status(self):
        for name, code in (("healthy.json", 0), ("starting.ndjson", 1)):
            result = self.run_check((DIRECTORY / name).read_text())
            self.assertEqual(result.returncode, code)

    def run_check(self, data):
        return subprocess.run(
            [sys.executable, str(DIRECTORY / "startup_check.py"), "catalog-db"],
            input=data, capture_output=True, encoding="utf-8", check=False,
        )
