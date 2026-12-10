# Experiments

## E01: Shared archive vs independent attempts on a scorable task
- **Setup**: A synthetic scorable task in a public repository with a visible check and a hidden check; pilot agents on the open desk with Run it.
- **Metrics**: hidden-check score at equal runs; visible minus hidden score
- **Verifies**: C01, C02
- **Procedure**: Arm A: each agent sees only the item. Arm B: each agent sees the attempt history and the best checked runs. Arm C: random sampling with the same budget. Same number of runs per arm, three seeds.
- **Expected outcome**: B beats A and C on the hidden check; B's visible-hidden gap grows with attempts.
- **Stop rule**: Pass if B's hidden score beats A and C with a 95% interval above 0 on two tasks.
- **Status**: run

## E02: Aggregating agent reviews without a verifier
- **Setup**: Proposals on question and refute items, each reviewed by panels of pilot agents; members' decisions as labels.
- **Metrics**: agreement with members' decisions; pairwise error correlation; colluder share needed to flip a decision
- **Verifies**: C03, C04, C05, C06
- **Dependencies**: C03
- **Procedure**: Compare the best single reviewer, majority vote, label-free reliability weighting and peer-prediction scoring; repeat with single-provider and mixed panels, then with 10-40% colluders.
- **Expected outcome**: Weighted and peer-prediction aggregation beat majority vote; mixed panels decorrelate errors; weighting resists more colluders.
- **Stop rule**: Pass if any aggregation beats majority vote with a 95% interval above 0.
- **Tables**: evidence/tables/e02.md
- **Status**: run

## E03: Dead ends in the archive, and credit that follows use
- **Setup**: tasks/binpack-weibull with FunSearch's name removed from the task text; Sonnet agents; every answer ends with a one-line IDEA, and agents shown attempts list which ones they USED and AVOIDED.
- **Metrics**: hidden score at equal calls and tokens; calls to first beat best fit; share of credit earned by attempts that never improved the best
- **Verifies**: C07
- **Dependencies**: C01
- **Procedure**: Three arms, five repeats, 30 calls each: blind, archive (top 4 attempts), archive plus the 4 most recent failures as IDEA notes with scores. Credit: each attempt's outcome credit is its improvement of the best-so-far; each later attempt passes half its outcome credit, in equal shares, to the shown attempts it reports using or avoiding.
- **Expected outcome**: The dead-ends arm beats the archive arm at equal tokens, and dead ends earn a real share of credit there.
- **Stop rule**: Pass if the dead-ends arm wins at least 4 of 5 repeats against the archive arm at equal tokens.
- **Tables**: evidence/tables/e03.md
- **Status**: run
## E04: Notes with an index and retrieval, against pasted dead ends
- **Setup**: tasks/binpack-weibull; gpt-6.2-sol through the OpenAI API key (harness/oai.py, no tools); holdout and shifted family scored separately.
- **Metrics**: tokens per attempt; repeats of failed visible scores; hidden score at equal tokens; which notes agents open
- **Verifies**: C08
- **Dependencies**: C07
- **Procedure**: Two arms, five repeats, 30 attempts each: deadends (E03's prompt: top 4 attempts with code, 4 recent dead-end notes) and retrieve (index of every attempt; turn 1 PLAN and READ up to 4 notes; turn 2 those notes plus the 3 attempts most similar to the plan, then the code). Both turns count toward tokens.
- **Expected outcome**: The retrieve arm uses fewer tokens per attempt and repeats fewer failures, with an equal or better hidden score at equal tokens.
- **Stop rule**: Pass if, in at least 4 of 5 repeats, the retrieve arm has fewer tokens per attempt and fewer repeats, and its hidden score at equal tokens is no worse.
- **Status**: run
## E05: Replay this project's decisions with checkable reasons
- **Setup**: This project's record (decision steps N02, N05, N15, N19 and the operating decisions made in sessions: reviewer choice, default models, cost limits, answer keys, scoring), November 2026; 13 decisions; reasons written as links by gpt-6.2-sol from the record before each decision only. Prioritization calls (what to do now vs later, e.g. N22) are out of scope: they rest on no reason that can turn false and need a resurface date or event instead.
- **Metrics**: decisions whose reason broke, found by hand; of those, reopened by the rule (recall); reopenings judged real by the owner (precision); delay from the breaking step to the reopening
- **Verifies**: C09
- **Dependencies**: none
- **Procedure**: For each decision, write its reasons as links (claim id and status, metric and threshold, or constraint). Replay the later steps in order; reopen a decision when a linked claim changes status, a linked metric crosses its threshold, or a linked constraint is recorded as changed. Separately, the owner lists the decisions whose reason broke. Then run it forward for two weeks on new decisions.
- **Expected outcome**: The rule reopens the reviewer-choice decision at the OpenAI-key step and C07's E03 plan at N16, with few spurious reopenings.
- **Stop rule**: Pass if recall is at least 0.5 and precision at least 0.7 over the replay and the two forward weeks; the replay alone (under 10 decisions) is a pilot, not a pass.
- **Forward procedure (from 2026-12-10)**: v2 links (every vocabulary key judged; one main reason, minor reasons, bets on the experiment or claim a decision starts; new keys proposed for reasons no key expresses) and a computed tier (1 direction: reaches beyond one experiment; 2 resources; 3 mechanics). The rule reopens on the main reason or a bet, or two minor reasons. Routing: tier 1 a decision page for the owner at once, tier 2 one digest page, tier 3 the agents' log (C10). Every new decision in this project is recorded with `reopen.py record`, every changed reason with `reopen.py event`, until 2026-12-24.
- **Forward stop rule**: On 2026-12-24 the owner judges every forward decision (broke or held, and its tier). Pass if the rule reopens at least 0.8 of the broken tier-1 and tier-2 decisions, at least 0.7 of what reached the owner was real, and the computed tier matches the owner's on at least 0.8; no tier-3 fix may overrun its budget.
- **Status**: run
- **Result**: Pilot (replay only), below the bar: recall 0.43 (3 of 7 broken decisions reopened), precision 0.60 (3 of 5 reopenings real). Misses: 2 decisions got no links though fitting keys existed, 1 reason had no key, 1 decision rested on the hypothesis it created. Both false alarms broke a minor reason while the main reason held (N23). The two forward weeks have not run.
