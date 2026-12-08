# SQLite Commit Check

This standalone example verifies that an update to a test-result ledger is visible
from a fresh connection after commit and that a later rollback preserves that
committed result. The same check name is seeded in two synthetic batches so the
summary also detects updates applied to the wrong batch.

From the repository root, with Python 3.9 or later:

```sh
python3 -B examples/sqlite-commit-check/commit_check.py
python3 -B -m unittest discover -s examples/sqlite-commit-check -v
```

The example prints a PASS message and exits 0 when all three snapshots match.
An unexpected snapshot or database error prints a FAIL message and exits 1.
It uses only the Python standard library. Each run creates its own temporary
database, opens a fresh read-only connection for each snapshot, and removes
the file at exit. It takes no database path and uses synthetic data.
