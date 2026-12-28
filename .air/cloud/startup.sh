#!/usr/bin/env bash
# JetBrains Air environment bootstrap for Cloud9 RiftBrief.
# Verifies Python 3, enforces zero leaked GRID dataset files, and runs unit tests.

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$PROJECT_ROOT"

PYTHON_BIN="${PYTHON_BIN:-$(command -v python3.14 || command -v python3)}"
echo "[JetBrains Air] Using Python: $($PYTHON_BIN --version)"

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  LEAKED="$(git ls-files | grep -Ei '\.(zst|jsonl|csv|parquet|sqlite|duckdb)$|stl-hackathon-2026-grid-starter' || true)"
  if [ -n "$LEAKED" ]; then
    echo "[JetBrains Air] ERROR: Proprietary GRID data files tracked in git:" >&2
    echo "$LEAKED" >&2
    exit 1
  fi
fi

"$PYTHON_BIN" -m unittest discover -s tests -v
echo "[JetBrains Air] RiftBrief environment verified."
