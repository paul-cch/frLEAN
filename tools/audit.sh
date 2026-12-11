#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 tools/parse.py --check
python3 tools/gen_lean.py --check
python3 tools/audit_corpus.py
python3 tools/readme_assets.py --check

python3 - <<'SCAN'
import re
from pathlib import Path

forbidden = re.compile(
    r"\b(sorry|admit|native_decide|decideNative|unsafeCast)\b|^\s*axiom\b|@\[(extern|implemented_by)"
)
paths = [Path("FrLEAN.lean"), Path("Audit.lean"), *sorted(Path("FrLEAN").rglob("*.lean"))]
found = False
for path in paths:
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if forbidden.search(line):
            print(f"{path}:{number}:{line}")
            found = True
if found:
    raise SystemExit("Forbidden Lean construct found")
SCAN

lake env lean Audit.lean
