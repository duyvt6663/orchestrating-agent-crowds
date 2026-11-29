"""Online bin packing instances and the check of a packing (standard library only).

This file has an identical copy in .lush/verifier/binpack.py, so the verifier needs nothing outside its own folder; a
test keeps the two the same.

Families, as in FunSearch's bin packing (Romera-Paredes et al., Nature 2024):
- `u500`: OR-Library style, 500 items uniform on the integers 20..100, bin capacity 150.
- `weibull`: the shifted set, 1000 items from Weibull(scale 45, shape 3) rounded and clipped to 1..100, capacity 100.

Instances come only from `rng.random()` through exact arithmetic and a rounding, so the same seed gives the same items
on every Python version and platform.

A packing is, per instance, the bin index of each item in arrival order. It is valid when no bin goes over capacity and
it follows the online rule: bins open in order 0, 1, 2, ..., and an item opens a new bin only when it fits no open bin.
The score of an instance is its bins minus the L1 lower bound ceil(sum of sizes / capacity); lower is better.
"""

import hashlib
import math
import random

VISIBLE_SEED = 20261129
VISIBLE = (("u500", 5),)
HIDDEN = (("u500", 100), ("weibull", 50))
FAMILIES = {"u500": (150, 500), "weibull": (100, 1000)}  # capacity, items


class Invalid(ValueError):
    """The packing breaks a rule; the message says which."""


def _rng(seed: int, family: str, index: int) -> random.Random:
    digest = hashlib.sha256(f"{seed}:{family}:{index}".encode()).digest()
    return random.Random(int.from_bytes(digest, "big"))


def generate(seed: int, family: str, index: int) -> dict:
    capacity, n = FAMILIES[family]
    rng = _rng(seed, family, index)
    if family == "u500":
        items = [20 + int(rng.random() * 81) for _ in range(n)]
    else:
        items = [min(100, max(1, round(45 * (-math.log(1 - rng.random())) ** (1 / 3)))) for _ in range(n)]
    return {"name": f"{family}-{index}", "capacity": capacity, "items": items}


def instances(seed: int, plan: tuple[tuple[str, int], ...]) -> list[dict]:
    return [generate(seed, family, i) for family, count in plan for i in range(count)]


def visible_instances() -> list[dict]:
    return instances(VISIBLE_SEED, VISIBLE)


def lower_bound(instance: dict) -> int:
    return -(-sum(instance["items"]) // instance["capacity"])


def excess(instance: dict, assign: object) -> int:
    """Bins used over the L1 bound, or Invalid."""
    items, capacity = instance["items"], instance["capacity"]
    if not isinstance(assign, list) or len(assign) != len(items):
        raise Invalid(f"{instance['name']}: expected {len(items)} bin indices")
    left: list[int] = []
    for k, (size, b) in enumerate(zip(items, assign, strict=True)):
        if type(b) is not int or not 0 <= b <= len(left):
            raise Invalid(f"{instance['name']}: item {k} goes to bin {b!r}, not an open bin or the next new one")
        if b == len(left):
            if any(r >= size for r in left):
                raise Invalid(f"{instance['name']}: item {k} opens a new bin though an open bin fits it")
            left.append(capacity)
        if left[b] < size:
            raise Invalid(f"{instance['name']}: item {k} overfills bin {b}")
        left[b] -= size
    return len(left) - lower_bound(instance)


def score(insts: list[dict], result: object) -> tuple[float, dict[str, float]]:
    """Mean excess bins over all instances, and the mean per family, for a packing result
    {"instances": [{"name": ..., "assign": [...]}, ...]} in the same order as `insts`."""
    packed = result.get("instances") if isinstance(result, dict) else None
    if not isinstance(packed, list) or len(packed) != len(insts):
        raise Invalid(f"expected {len(insts)} packed instances")
    per: dict[str, list[int]] = {}
    for inst, got in zip(insts, packed, strict=True):
        if not isinstance(got, dict) or got.get("name") != inst["name"]:
            raise Invalid(f"expected instance {inst['name']} in this position")
        per.setdefault(inst["name"].split("-")[0], []).append(excess(inst, got.get("assign")))
    total = [x for xs in per.values() for x in xs]
    return sum(total) / len(total), {f: sum(xs) / len(xs) for f, xs in per.items()}
