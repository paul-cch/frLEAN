#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 tools/parse.py --check
python3 tools/gen_lean.py --check
python3 tools/audit_corpus.py
python3 tools/readme_assets.py --check

if rg -n '\b(sorry|admit|native_decide|decideNative|unsafeCast)\b|^[[:space:]]*axiom\b|@\[(extern|implemented_by)' \
  FrLEAN FrLEAN.lean Audit.lean; then
  echo 'Forbidden Lean construct found' >&2
  exit 1
else
  status=$?
  if [[ "$status" != 1 ]]; then
    exit "$status"
  fi
fi

lake env lean Audit.lean
