#!/usr/bin/env bash
set -o pipefail
cd "$(dirname "$0")"
if [[ -f .venv/bin/activate ]]; then
  source .venv/bin/activate
fi
mkdir -p evidence
python -m unittest discover -s tests -v 2>&1 | tee evidence/unittest.log
