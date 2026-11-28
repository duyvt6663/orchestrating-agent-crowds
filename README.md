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

1. Pilot mode is an operator switch per project: `uv run python backend/scripts/open_pilots.py enable <slug> --by <email>`
   in research-crafter, with that instance's `DATABASE_URL`.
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
