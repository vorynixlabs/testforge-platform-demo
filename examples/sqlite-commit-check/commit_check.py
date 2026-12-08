"""Run a persistence smoke test against a temporary SQLite test ledger."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def seed(database):
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("""
            CREATE TABLE checks (
                batch TEXT NOT NULL,
                name TEXT NOT NULL,
                passed INTEGER NOT NULL CHECK (passed IN (0, 1)),
                PRIMARY KEY (batch, name)
            )
        """)
        connection.executemany(
            "INSERT INTO checks (batch, name, passed) VALUES (?, ?, ?)",
            [("preview", "catalog", 0), ("release", "catalog", 0),
             ("release", "receipt", 1)],
        )


def set_result(database, batch, name, passed, *, commit):
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("BEGIN")
        updated = connection.execute(
            "UPDATE checks SET passed = ? WHERE batch = ? AND name = ?",
            (passed, batch, name),
        )
        if updated.rowcount != 1:
            raise ValueError("Expected exactly one matching check")
        if commit:
            connection.commit()
        else:
            connection.rollback()


def read_summary(database):
    uri = database.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        return connection.execute("""
            SELECT batch, COUNT(*), SUM(passed)
            FROM checks
            GROUP BY batch
            ORDER BY batch
        """).fetchall()


def verify():
    with TemporaryDirectory(prefix="sqlite-commit-check-") as scratch:
        database = Path(scratch) / "checks.sqlite"
        seed(database)
        baseline = read_summary(database)
        set_result(database, "release", "catalog", 1, commit=True)
        committed = read_summary(database)
        set_result(database, "release", "catalog", 0, commit=False)
        rolled_back = read_summary(database)

    for label, actual, expected in (
        ("seed", baseline, [("preview", 1, 0), ("release", 2, 1)]),
        ("commit", committed, [("preview", 1, 0), ("release", 2, 2)]),
        ("rollback", rolled_back, [("preview", 1, 0), ("release", 2, 2)]),
    ):
        if actual != expected:
            raise ValueError(f"{label} summary: expected {expected!r}, got {actual!r}")


def main():
    try:
        verify()
    except (sqlite3.Error, ValueError) as error:
        print(f"FAIL SQLite persistence: {error}")
        return 1
    print("PASS SQLite persistence: commit survived reconnect and rollback preserved it")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
