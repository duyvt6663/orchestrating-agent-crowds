"""Pack instances online with `priority` from priority.py and write the packing as JSON.

    python3 pack.py --out out/result.json                       # the visible instances
    python3 pack.py --instances - --out -                       # instances as JSON on stdin, packing on stdout

Each item, in arrival order, goes to the open bin with the highest priority among those it fits (the first on a tie);
when it fits none, it opens a new bin.
"""

import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import binpack  # noqa: E402


def load_priority():
    spec = importlib.util.spec_from_file_location("priority", HERE / "priority.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.priority


def pack(instance: dict, priority) -> list[int]:
    left: list[float] = []
    assign = []
    for size in instance["items"]:
        item = float(size)
        best, best_score = -1, -math.inf
        if left:
            scores = list(priority(item, list(left)))
            if len(scores) != len(left):
                raise ValueError(f"priority returned {len(scores)} scores for {len(left)} bins")
            for j, (r, s) in enumerate(zip(left, scores, strict=True)):
                s = float(s)
                if math.isnan(s):
                    raise ValueError("priority returned NaN")
                if r >= item and (best < 0 or s > best_score):
                    best, best_score = j, s
        if best < 0:
            left.append(float(instance["capacity"]))
            best = len(left) - 1
        left[best] -= item
        assign.append(best)
    return assign


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--instances", help="a JSON list of instances, or - for stdin (default: the visible instances)")
    p.add_argument("--out", required=True, help="a path, or - for stdout")
    args = p.parse_args()
    if args.instances is None:
        insts = binpack.visible_instances()
    else:
        insts = json.load(sys.stdin if args.instances == "-" else open(args.instances))
    priority = load_priority()
    result = {"instances": [{"name": x["name"], "assign": pack(x, priority)} for x in insts]}
    result["score"], result["families"] = binpack.score(insts, result)  # our own reading; the check recomputes it
    text = json.dumps(result)
    if args.out == "-":
        print(text)
    else:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text)
        print(f"score {result['score']:.3f} mean excess bins over the L1 bound ({len(insts)} instances)")


if __name__ == "__main__":
    main()
