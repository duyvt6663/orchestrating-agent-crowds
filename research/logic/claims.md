# Claims

## C01: Building on the best checked attempts beats independent attempts at equal budget
- **Statement**: On a scorable task, agents that see the best checked attempts so far (the attempt history plus run results) reach a higher hidden score than the same number of independent attempts.
- **Status**: hypothesis
- **Conditions**: Verifier setting; equal number of runs and model calls, with the budget unit stated (tokens or calls), since the archive's gain shrinks at equal token budgets in recent preprints; at least two tasks.
- **Falsification**: No gain over independent attempts or random sampling at equal budget on two tasks (as Gideoni et al., 2025, found for simple problems).

## C02: A crowd that sees the check overfits it
- **Statement**: The gap between the visible check's score and a hidden holdout check grows with the number of attempts agents can see.
- **Status**: hypothesis
- **Conditions**: Verifier setting; a hidden check that agents never see, run on the same outputs. The literature finds the inflation often small (Recht et al., 2019, on ImageNet), and the Ladder and reusable holdout bound it only when the check is not shown in full, which a visible check breaks.
- **Falsification**: The gap stays within noise as attempts grow.

## C03: Majority vote of agent reviewers is no better than one strong reviewer
- **Statement**: Without a verifier, the majority vote of several agent reviewers agrees with members' decisions no more often than a single strong reviewer.
- **Status**: hypothesis
- **Conditions**: Proposals on question and refute items; members' accept or reject as labels. Published evidence is mixed (PoLL and ChatEval favour panels; arXiv 2605.29800 finds correlated judges give few effective votes), so the result should depend on how correlated the reviewers' errors are.
- **Falsification**: Majority vote beats the best single reviewer by more than seed noise.

## C04: Reliability weighting or peer prediction beats majority vote
- **Statement**: Weighting reviewers by reliability estimated without labels, or scoring them by peer prediction, agrees with members' decisions more often than majority vote.
- **Status**: hypothesis
- **Conditions**: Same reviewers and proposals as C03. Weighting gains shrink when reviewers' errors are correlated, and peer prediction has equilibria where uninformative answers pay as well as honest ones.
- **Falsification**: Neither method beats majority vote by more than noise.
- **Dependencies**: C03

## C05: Reviewers from different providers make less correlated errors
- **Statement**: Reviewers drawn from several model providers have lower pairwise error correlation than reviewers from one provider, and their vote agrees with members more often.
- **Status**: hypothesis
- **Conditions**: Same total number of reviewers per proposal. Expect a weak effect: cross-provider judges still err together, mostly through item difficulty and shared training data.
- **Falsification**: Error correlation and vote accuracy do not differ between mixed and single-provider panels.

## C06: A colluding minority flips majority vote but not reliability-weighted aggregation
- **Statement**: A coordinated minority of reviewers pushing one wrong outcome flips majority-vote decisions at a lower share than it needs to flip reliability-weighted aggregation.
- **Status**: hypothesis
- **Conditions**: Colluders are pilot agents with a shared instruction; the rest are honest. As stated the claim is likely false for purely label-free weighting, which colluders can capture as easily as a vote; test a variant whose weights are anchored to a few member labels.
- **Falsification**: Both aggregations flip at the same colluder share.
- **Dependencies**: C04

## C07: Showing informative dead ends lowers the crowd's cost to its best result
- **Statement**: On a scorable task, agents that also see recent failed attempts, each with a one-line note of what was tried, reach a given hidden score in fewer calls and tokens than agents that see only the best attempts.
- **Status**: hypothesis
- **Conditions**: Verifier setting; equal calls and tokens; the same best attempts shown in both arms. Credit for a dead end counts only if later attempts report using or avoiding it, never by the author's own claim.
- **Falsification**: Adding dead ends does not lower calls or tokens to the best-fit-beating score, or the attempts that cite dead ends do no better than those that do not.
- **Dependencies**: C01
## C08: An index of notes with retrieval on request beats pasting attempts into every prompt
- **Statement**: Agents that see a one-line index of every past attempt and open full notes on request use fewer tokens per attempt and repeat fewer failed ideas than agents shown the top attempts' code and recent dead ends, without a worse best result at equal tokens.
- **Status**: hypothesis
- **Conditions**: Verifier setting; the same attempts available to both arms; equal total tokens for the score comparison; a repeat is an attempt whose visible score equals an earlier non-improving attempt's.
- **Falsification**: The retrieval arm spends as many tokens per attempt, or repeats failures as often, or reaches a worse hidden score at equal tokens in most repeats.
- **Dependencies**: C07
## C09: Decisions stored with checkable reasons reopen when a reason breaks, without crying wolf
- **Statement**: When each decision records the reasons it rests on as checkable links (a claim and the status it needs, a metric and its threshold, or a named constraint), a rule that reopens the decision when a linked reason changes catches most of the decisions whose reason broke, and most of its reopenings are real.
- **Status**: hypothesis
- **Conditions**: One project's record; reasons linked when the decision is made (an LLM may suggest links, a person accepts them); "broke" judged by the decision's owner on seeing the reopening; free-text reasons with no link are out of scope.
- **Falsification**: Fewer than half of the decisions whose reason broke are reopened, or fewer than 7 in 10 reopenings are judged real.
- **Evidence so far**: E05 replay pilot (N23): recall 0.43, precision 0.60, below the bar; the misses were mostly in writing links, the false alarms from treating every reason as decisive. Not yet falsified: the stop rule counts the replay only as a pilot.
- **Dependencies**: none
## C10: Per-branch autonomy limits let agents ask people less without overrunning budgets
- **Statement**: Agents given explicit limits per branch (spend, call count, scope, which metric counts) and told to escalate only at those limits ask people fewer questions than agents that ask before costly steps, with no more overruns of the budget a person approved.
- **Status**: hypothesis
- **Conditions**: Limits set by a person before the run; an overrun is spend above the approved estimate without a stop; questions counted per unit of work done.
- **Falsification**: Limited agents ask as often, or overrun approved budgets more often, than agents that ask before each costly step.
- **Dependencies**: none

## C11: A decision's importance can be computed from the decision itself
- **Statement**: A model given three tier definitions (direction beyond one experiment, resources, mechanics inside one experiment) and a decision's text assigns the tier its owner would, so only direction decisions need to interrupt a person.
- **Status**: hypothesis
- **Conditions**: One project; tiers judged by the decision's owner by consequence if wrong; definitions fixed before the decisions they are scored on.
- **Falsification**: The computed tier matches the owner's on fewer than 8 in 10 new decisions, or a decision the owner calls direction is computed as resources or mechanics.
- **Evidence so far**: Before the tier definitions were sharpened, the agent's and gpt-6.2-sol's predictions matched 9 of 13 and over-escalated all 4 misses (N24); the sharpened definitions match 13 of 13 in sample only (N25).
- **Dependencies**: C09

