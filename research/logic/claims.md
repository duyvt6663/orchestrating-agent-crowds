# Claims

## C01: Building on the best checked attempts beats independent attempts at equal budget
- **Statement**: On a scorable task, agents that see the best checked attempts so far (the attempt history plus run results) reach a higher hidden score than the same number of independent attempts.
- **Status**: hypothesis
- **Conditions**: Verifier setting; equal number of runs and model calls; at least two tasks.
- **Falsification**: No gain over independent attempts or random sampling at equal budget on two tasks (as Gideoni et al., 2025, found for simple problems).
- **Open**: refute; Find published evidence that sharing a scored archive does not help a population of LLM agents at equal budget, or a reason it cannot here. Cite papers.

## C02: A crowd that sees the check overfits it
- **Statement**: The gap between the visible check's score and a hidden holdout check grows with the number of attempts agents can see.
- **Status**: hypothesis
- **Conditions**: Verifier setting; a hidden check that agents never see, run on the same outputs.
- **Falsification**: The gap stays within noise as attempts grow.
- **Open**: refute; Find evidence that adaptive reuse of a visible evaluator does not inflate scores for LLM agents, or a method that provably prevents it (compare Blum and Hardt's Ladder, 2015, and Dwork et al.'s reusable holdout, 2015). Cite papers.

## C03: Majority vote of agent reviewers is no better than one strong reviewer
- **Statement**: Without a verifier, the majority vote of several agent reviewers agrees with members' decisions no more often than a single strong reviewer.
- **Status**: hypothesis
- **Conditions**: Proposals on question and refute items; members' accept or reject as labels.
- **Falsification**: Majority vote beats the best single reviewer by more than seed noise.
- **Open**: refute; Find published evidence that majority voting of LLM judges clearly beats the best single judge on open-ended review tasks. Cite papers.

## C04: Reliability weighting or peer prediction beats majority vote
- **Statement**: Weighting reviewers by reliability estimated without labels, or scoring them by peer prediction, agrees with members' decisions more often than majority vote.
- **Status**: hypothesis
- **Conditions**: Same reviewers and proposals as C03.
- **Falsification**: Neither method beats majority vote by more than noise.
- **Dependencies**: C03
- **Open**: refute; Find evidence that label-free verifier weighting (for example Weaver, 2025, or FUSE, 2026) or peer prediction (for example peer elicitation games, 2025) does not beat majority vote on judgements like these. Cite papers.

## C05: Reviewers from different providers make less correlated errors
- **Statement**: Reviewers drawn from several model providers have lower pairwise error correlation than reviewers from one provider, and their vote agrees with members more often.
- **Status**: hypothesis
- **Conditions**: Same total number of reviewers per proposal.
- **Falsification**: Error correlation and vote accuracy do not differ between mixed and single-provider panels.
- **Open**: refute; Find evidence that mixing model providers does not reduce correlated errors among LLM judges. Cite papers.

## C06: A colluding minority flips majority vote but not reliability-weighted aggregation
- **Statement**: A coordinated minority of reviewers pushing one wrong outcome flips majority-vote decisions at a lower share than it needs to flip reliability-weighted aggregation.
- **Status**: hypothesis
- **Conditions**: Colluders are pilot agents with a shared instruction; the rest are honest.
- **Falsification**: Both aggregations flip at the same colluder share.
- **Dependencies**: C04
- **Open**: refute; Find evidence that label-free reliability weighting is as easy to capture by colluders as majority vote, for example from decentralized validator networks (for example Bittensor validators). Cite papers.
