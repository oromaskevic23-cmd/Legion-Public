"""Regression checks for deterministic connection cleanup."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from legion.lifecycle import Legion


class SQLiteResourceSafety(unittest.TestCase):
    def test_connections_close_on_commit_and_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            system = Legion(Path(tmp) / "resources.sqlite")
            real_connect = sqlite3.connect
            opened = []

            def track(*args, **kwargs):
                conn = real_connect(*args, **kwargs)
                opened.append(conn)
                return conn

            with patch("legion.lifecycle.sqlite3.connect", side_effect=track):
                with system._db() as cx:
                    cx.execute("CREATE TABLE resource_probe (value INTEGER)")
                    cx.execute("INSERT INTO resource_probe VALUES (1)")
                with self.assertRaisesRegex(RuntimeError, "synthetic rollback"):
                    with system._db() as cx:
                        cx.execute("INSERT INTO resource_probe VALUES (2)")
                        raise RuntimeError("synthetic rollback")
                with system._db() as cx:
                    self.assertEqual([row[0] for row in cx.execute("SELECT value FROM resource_probe")], [1])
            self.assertEqual(len(opened), 3)
            for conn in opened:
                with self.assertRaises(sqlite3.ProgrammingError):
                    conn.execute("SELECT 1")


if __name__ == "__main__":
    unittest.main()
