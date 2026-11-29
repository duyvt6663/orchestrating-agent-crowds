"""Score a packing of the visible instances: mean excess bins over the L1 bound, lower is better."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import binpack  # noqa: E402


def main() -> int:
    try:
        result = json.loads(Path(sys.argv[1]).read_text())
        score, families = binpack.score(binpack.visible_instances(), result)
    except (OSError, ValueError) as exc:  # binpack.Invalid and bad JSON are ValueErrors
        print(json.dumps({"error": str(exc)[:500]}))
        return 1
    print(json.dumps({"score": score, "families": families}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
