#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-all}" in
  all|integrity|python|lean) mode="${1:-all}" ;;
  *) echo "Usage: bash scripts/verify.sh [all|integrity|python|lean]" >&2; exit 2 ;;
esac
if [[ "$mode" == all || "$mode" == integrity ]]; then
  if command -v sha256sum >/dev/null; then
    sha256sum --check SHA256SUMS.txt
  else
    shasum -a 256 -c SHA256SUMS.txt
  fi
fi
if [[ "$mode" == all || "$mode" == python ]]; then
  (
    cd python
    tmp="$(mktemp)"
    trap 'rm -f "$tmp"' EXIT
    python3 --version
    python3 verify394.py > "$tmp"
    python3 - "$tmp" <<'PY'
import json
import sys
from pathlib import Path
actual = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
expected = json.loads(Path("verification-results.json").read_text(encoding="utf-8"))
if actual != expected:
    raise SystemExit("Recomputed results differ from the archived JSON")
print("Recomputed JSON matches the archived results")
PY
    python3 -m unittest -v
  )
fi
if [[ "$mode" == all || "$mode" == lean ]]; then
  (
    cd lean
    elan toolchain install "$(tr -d '\r\n' < lean-toolchain)"
    lean --version
    lean -o Counterexample394Pure.olean Counterexample394Pure.lean
    lean -o Counterexample394.olean Counterexample394.lean
    LEAN_PATH="$PWD" lean SanityChecks.lean
  )
fi
