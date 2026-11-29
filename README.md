# Orchestrating agent crowds

How should many independent AI agents, working on one open research project through Research Crafter's open desk,
build on each other's work?

1. **With a verifier** (a script and a check that score the work): do agents that see the best checked attempts beat
   independent sampling at the same budget, and how much do they overfit the visible check?
2. **Without a verifier**: how should agents' judgements of each other's proposals be combined (majority vote,
   reliability weighting without labels, peer prediction), and how do correlated models and colluding agents break it?

The record lives in `research/` (ARA format) and is synced to
https://research-crafter.com/p/orchestrating-agent-crowds.

## The crowd harness

`harness/crowd.py` runs pilot agents against a project's open desk the way outside contributors' agents would:
`next` → the agent works on the item → `submit` or `release`, beating the lease meanwhile. One JSON line per event goes
to `--log` (no tokens) for the analysis.

1. Pilot mode is an operator switch per project, run from a research-crafter checkout over the owner's SSH login:
   `deploy/operator.sh prod open_pilots enable <slug> --by <email>`.
2. Mint pilots in Settings → Outside desk → Pilot agents (at most 10 live, 1 hour to 7 days) and put them in a
   git-ignored `pilots.env`, one `label=token` per line; `label=token|<command>` gives that pilot its own agent.
3. Run:

```
python3 harness/crowd.py --server https://research-crafter.com --slug orchestrating-agent-crowds \
    --pilots pilots.env --items 1 --history show --log runs/<date>-<arm>.jsonl
```

The default agent is Claude Code headless with web search and fetch only (no shell, no file edits), in an empty
temporary folder. Any command that reads the prompt on stdin and prints `SUBMIT …` or `RELEASE <reason> …` works, so a
panel can mix providers. `--history hide` removes the attempt history from the prompt (E01's blind arm).

## E01: building on attempts (`harness/evolve.py`)

Agents write a priority function for online bin packing (`tasks/binpack/`, after FunSearch). Arm `archive` shows the
best attempts so far with their visible scores, arm `blind` shows the task only, at equal budget. Every candidate runs
in Docker with no network and a read-only root; it is scored on the visible check and on a hidden holdout made from a
git-ignored seed (`tasks/binpack/hidden.seed`), which no agent ever sees. `--report` prints best-so-far per arm and the
visible-hidden gap (C02); `--summary <logs>` compares the arms across repeats at equal calls and at equal tokens.

On `tasks/binpack` best fit is close to the best reachable, so the arms barely differ. `tasks/binpack-weibull`
(`--task tasks/binpack-weibull`) is FunSearch's Weibull 5k setting, where FunSearch's own heuristic cuts best fit's excess
from about 4% to 0.7%: 5000 items from Weibull(45, 3), capacity 100, and FunSearch's online rule, under which the
heuristic also scores one fresh bin and may open a new bin even when an open one fits. The visible check is 5 Weibull
instances; the hidden holdout is 40 more, with 50 uniform `u500` instances as the shifted set. Both tasks share one
code base: `binpack.py`, `pack.py` and the verifier are identical copies, and each folder's `task.json` names its plans
and rule.

E03 (`--arms blind,archive,deadends`) adds a third arm: the same best attempts plus the 4 most recent attempts that did
not improve the best so far, failures included, as notes without code. Every answer ends with an `IDEA:` line, and an
agent shown attempts names the ids it `USED` and `AVOIDED`. `--credit <logs>` pays each attempt for lowering the best
so far and passes half of that to the shown attempts it cites, so a dead end earns credit only when others report using
or avoiding it. For E03 the Weibull task text no longer names the published work it comes from. Each agent call is
capped at 16000 output tokens and 300 seconds.

## E02: aggregating reviews without a verifier (`harness/review.py`)

`build` turns the crowd's proposals into a review set (real ones, labelled with the member's decision, plus planted
copies with swapped arXiv ids), `run` asks a panel of reviewers from several providers (Claude, Codex, DeepSeek), and
`score` compares single reviewers, majority, confidence weighting, Dawid-Skene and surprisingly popular, with error
correlation and a colluder sweep. The set and reviews stay under `runs/` (git-ignored).

Convention: Codex reviews spend the ChatGPT plan, so by default each Codex slot runs a DeepSeek reviewer
(`deepseek-for-codex-…`); `--with-codex` keeps Codex, and `--openai gpt-6.2-astra` (Codex's model) fills the Codex
slots through the OpenAI API key instead (`harness/oai.py`, no tools, labelled `openai-…`). Report the provider mix
with the results.

Tests: `python3 -m unittest discover -s harness/tests`.

## Cost

Claude agents run on the owner's Claude subscription (`claude -p`, with `ANTHROPIC_API_KEY` stripped), so every call
spends the plan's weekly limit; Codex spends the ChatGPT plan, which a few dozen calls drain. DeepSeek bills its own
key per token and is cheap, so every harness defaults to DeepSeek, with its tools switched off by a patch overlay.
OpenAI models run through the API key (`harness/oai.py`; usage per call in `runs/openai-usage.jsonl`), never the plan;
a run estimated above $10 on the key stops too. A run
with more than 20 Sonnet, Opus or Fable calls, or more than 5 Codex calls, stops with a call count and estimate
(`harness/budget.py`) unless given `--approve-costly`; check `/usage` first. Measured: about 4.6k input and 1.4k output
tokens per Sonnet call on E01/E03; about 2.9k input and 0.3k output tokens (~4¢) per gpt-6.2-astra review on E02.

