"""Check a single named service in Docker Compose status output."""

import argparse
import json
import sys


def read_rows(text):
    """Accept a JSON array, an object, or newline-delimited objects."""
    text = text.strip()
    if not text:
        return []
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        value = [json.loads(line) for line in text.splitlines() if line.strip()]
    rows = value if isinstance(value, list) else [value]
    if any(not isinstance(row, dict) or not isinstance(row.get("Service"), str)
           for row in rows):
        raise ValueError("expected Compose service objects")
    return rows


def evaluate(rows, service):
    matches = [row for row in rows if row["Service"] == service]
    if not matches:
        return "service is missing"
    if len(matches) != 1:
        return "expected exactly one container"
    row = matches[0]
    if row.get("State") != "running":
        return "container is not running"
    if row.get("Health") != "healthy":
        return "container is not healthy"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("service", help="Compose service name")
    args = parser.parse_args()
    try:
        rows = read_rows(sys.stdin.read())
    except (ValueError, OSError):
        print("ERROR: expected valid Docker Compose status JSON", file=sys.stderr)
        return 2
    problem = evaluate(rows, args.service)
    if problem:
        print(f"FAIL: {problem}", file=sys.stderr)
        return 1
    print("PASS: service is running and healthy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
