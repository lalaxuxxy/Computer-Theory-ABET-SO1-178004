#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "=== Running Mini-Lang Full Test Suite ==="
python3 tests/run_tests.py

echo ""
echo "=== Verifying CLI compile & run scripts ==="
TMP_TAC="$(mktemp)"
trap 'rm -f "$TMP_TAC"' EXIT

bash scripts/compile.sh tests/integration/13_factorial.src -o "$TMP_TAC"
ACTUAL_OUT="$(bash scripts/run.sh "$TMP_TAC")"
if [ "$ACTUAL_OUT" != "720" ]; then
    echo "CLI verification failed: expected 720, got $ACTUAL_OUT"
    exit 1
fi
echo "CLI compile.sh + run.sh verified (13_factorial.src -> 720)"
