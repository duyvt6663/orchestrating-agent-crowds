#!/usr/bin/env bash
# The visible check: re-derive the visible instances and score the packing in $LUSH_JUDGED/result.json (the run's out/).
# Prints {"score": ..., "families": {...}} and exits 0 for a valid packing; exits 1 and says why otherwise.
set -euo pipefail
python3 check.py "${LUSH_JUDGED:?LUSH_JUDGED is not set}/result.json"
