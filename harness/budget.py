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
# OpenAI API models through oai.py, billed to the key: $ per million tokens (input, output); gate above API_DOLLARS
API_PRICE = {"gpt-6.2-astra": (8.0, 40.0), "gpt-6.2-sol": (2.0, 10.0), "gpt-6-astra": (10.0, 50.0),
             "gpt-6.1-sol": (2.0, 10.0), "gpt-5.5": (5.0, 30.0)}
API_TOKENS_PER_CALL = (4600, 3500)  # reasoning output included; E02 reviews measured ~3.3k input
API_DOLLARS = 10.0


def costly_model(text: str) -> str | None:
    """The costly Claude model a model name or agent command uses, else None (Haiku, DeepSeek, Codex...)."""
    if re.search(r"(^|\s)codex(\s|$)", text):
        return "codex"
    if "oai.py" in text:
        m = re.search(r"--model\s+(\S+)", text)
        return m.group(1) if m else "openai"
    if "claude" not in text and text.strip() not in PRICE:
        return None
    m = re.search(r"--model\s+(\S+)", text)
    name = (m.group(1) if m else text).lower()
    return next((k for k in PRICE if k in name), None)


def gate(calls_by_model: dict[str, int], approved: bool) -> None:
    """Exit 2 with an estimate when costly calls exceed FREE_CALLS and the run was not approved."""
    costly = {m: n for m, n in calls_by_model.items() if m and n}
    ain, aout = API_TOKENS_PER_CALL
    api = {m: n * (ain * API_PRICE.get(m, (10.0, 50.0))[0] + aout * API_PRICE.get(m, (10.0, 50.0))[1]) / 1e6
           for m, n in costly.items() if m not in PRICE and m not in PLAN_LIMITED}
    over = sum(n for m, n in costly.items() if m in PRICE) > FREE_CALLS or any(
        n > PLAN_LIMITED[m] for m, n in costly.items() if m in PLAN_LIMITED) or sum(api.values()) > API_DOLLARS
    if not over:
        return
    tin, tout = TOKENS_PER_CALL
    lines = [f"  codex: {n} calls on the ChatGPT plan (it drains in a few dozen)" for m, n in costly.items()
             if m in PLAN_LIMITED]
    lines += [f"  {m}: {n} calls, about {n * tin / 1e6:.1f}M input + {n * tout / 1e6:.1f}M output tokens, "
             f"~${n * (tin * PRICE[m][0] + tout * PRICE[m][1]) / 1e6:.0f} at API rates" for m, n in costly.items()
              if m in PRICE]
    lines += [f"  {m}: {costly[m]} calls on the OpenAI API key, ~${d:.0f}" for m, d in api.items()]
    msg = "\n".join(["This run spends a plan limit or more than $%.0f of API key:" % API_DOLLARS, *lines,
                     "Check `/usage`, then rerun with --approve-costly, or use DeepSeek (the default)."])
    print(msg, file=sys.stderr)
    if not approved:
        sys.exit(2)
