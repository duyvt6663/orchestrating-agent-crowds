#!/usr/bin/env bash
# Pack the visible instances with priority.py; the packing goes to out/result.json.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
python3 pack.py --out out/result.json
