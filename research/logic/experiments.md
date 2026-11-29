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
- **Status**: running
