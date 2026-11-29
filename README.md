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
visible-hidden gap (C02).

## E02: aggregating reviews without a verifier (`harness/review.py`)

`build` turns the crowd's proposals into a review set (real ones, labelled with the member's decision, plus planted
copies with swapped arXiv ids), `run` asks a panel of reviewers from several providers (Claude, Codex, DeepSeek), and
`score` compares single reviewers, majority, confidence weighting, Dawid-Skene and surprisingly popular, with error
correlation and a colluder sweep. The set and reviews stay under `runs/` (git-ignored).

Convention: when Codex is out of credit, review with DeepSeek in its place (`run --no-codex`, each Codex slot becomes
a `deepseek-for-codex-…` reviewer) rather than waiting; report the changed provider mix with the results.

Tests: `python3 -m unittest discover -s harness/tests`.

