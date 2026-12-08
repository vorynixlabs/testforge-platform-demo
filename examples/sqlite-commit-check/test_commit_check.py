import sqlite3
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from commit_check import read_summary, seed, set_result


class CommitCheckTests(unittest.TestCase):
    def test_commit_changes_only_selected_batch(self):
        with TemporaryDirectory() as scratch:
            database = Path(scratch) / "results ? #.sqlite"
            seed(database)
            set_result(database, "release", "catalog", 1, commit=True)
            self.assertEqual(read_summary(database), [("preview", 1, 0), ("release", 2, 2)])

    def test_failed_or_uncommitted_write_does_not_change_results(self):
        with TemporaryDirectory() as scratch:
            database = Path(scratch) / "results.sqlite"
            seed(database)
            original = read_summary(database)
            set_result(database, "release", "catalog", 1, commit=False)
            with self.assertRaises(ValueError):
                set_result(database, "missing", "catalog", 1, commit=True)
            with self.assertRaises(sqlite3.IntegrityError):
                set_result(database, "release", "catalog", 2, commit=True)
            self.assertEqual(read_summary(database), original)

    def test_reader_does_not_create_missing_database(self):
        with TemporaryDirectory() as scratch:
            database = Path(scratch) / "missing.sqlite"
            with self.assertRaises(sqlite3.OperationalError):
                read_summary(database)
            self.assertFalse(database.exists())

    def test_runnable_example(self):
        command = Path(__file__).with_name("commit_check.py")
        result = subprocess.run(
            [sys.executable, "-B", str(command)], capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("commit survived reconnect", result.stdout)
