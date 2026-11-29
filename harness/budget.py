"""The cost gate shared by the harnesses. Claude agents run on the owner's Claude subscription (`claude -p` with
ANTHROPIC_API_KEY stripped), so every call spends the plan's weekly limit. Bulk runs default to Haiku or DeepSeek; a
run that would make more than FREE_CALLS calls on a costly model stops with an estimate unless --approve-costly is given.
"""

import re
import sys

FREE_CALLS = 20
# API-equivalent $ per million tokens (input, output), and measured tokens per call on E01/E03 (input, output)
PRICE = {"opus": (4.0, 20.0), "sonnet": (2.0, 10.0), "fable": (8.0, 40.0)}
TOKENS_PER_CALL = (4600, 1400)


PLAN_LIMITED = {"codex": 5}  # ChatGPT plan: a few dozen calls drain it


def costly_model(text: str) -> str | None:
    """The costly Claude model a model name or agent command uses, else None (Haiku, DeepSeek, Codex...)."""
    if re.search(r"(^|\s)codex(\s|$)", text):
        return "codex"
    if "claude" not in text and text.strip() not in PRICE:
        return None
    m = re.search(r"--model\s+(\S+)", text)
    name = (m.group(1) if m else text).lower()
    return next((k for k in PRICE if k in name), None)


def gate(calls_by_model: dict[str, int], approved: bool) -> None:
    """Exit 2 with an estimate when costly calls exceed FREE_CALLS and the run was not approved."""
    costly = {m: n for m, n in calls_by_model.items() if m and n}
    over = sum(n for m, n in costly.items() if m in PRICE) > FREE_CALLS or any(
        n > PLAN_LIMITED[m] for m, n in costly.items() if m in PLAN_LIMITED)
    if not over:
        return
    tin, tout = TOKENS_PER_CALL
    lines = [f"  codex: {n} calls on the ChatGPT plan (it drains in a few dozen)" for m, n in costly.items()
             if m in PLAN_LIMITED]
    lines += [f"  {m}: {n} calls, about {n * tin / 1e6:.1f}M input + {n * tout / 1e6:.1f}M output tokens, "
             f"~${n * (tin * PRICE[m][0] + tout * PRICE[m][1]) / 1e6:.0f} at API rates" for m, n in costly.items()
              if m in PRICE]
    msg = "\n".join(["This run spends a plan limit (Claude subscription or ChatGPT):", *lines,
                     "Check `/usage`, then rerun with --approve-costly, or use DeepSeek (the default)."])
    print(msg, file=sys.stderr)
    if not approved:
        sys.exit(2)
