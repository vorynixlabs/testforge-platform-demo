# Compose Startup Check

Verify that a required Docker Compose service has exactly one container and
reports both `running` and `healthy`. Include stopped containers in the
snapshot so an exited dependency produces an explicit failure.

From the repository root, run the dependency-free Python example:

```bash
python3 -B examples/compose-startup-check/startup_check.py catalog-db \
  < examples/compose-startup-check/healthy.json
python3 -B -m unittest discover -s examples/compose-startup-check -v
```

The CLI accepts a JSON array, a single object, or newline-delimited objects
from Compose. It returns `0` for a healthy service, `1` for a failed startup
check and `2` for invalid input. The included `starting.ndjson` exits with `1`.

To exercise the live example with Docker Compose v2, use Bash:

```bash
set -euo pipefail
file=examples/compose-startup-check/compose.yaml
project=compose-startup-demo-$$
trap 'docker compose -p "$project" -f "$file" down --volumes' EXIT
docker compose -p "$project" -f "$file" up -d --wait --wait-timeout 60
docker compose -p "$project" -f "$file" ps --all --format json |
  python3 -B examples/compose-startup-check/startup_check.py catalog-db
```

The example database is disposable, with no published ports or host volume
mounts. It uses trust authentication on an internal network for local
demonstration only. The snapshot check does not replace ongoing monitoring or
an application-level query.
