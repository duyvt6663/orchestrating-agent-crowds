# Related work

## RW01: AlphaEvolve: A coding agent for scientific and algorithmic discovery (Novikov et al., 2025, arXiv 2506.13131)
LLM proposers mutate programs from an archive scored by an automatic evaluator. The verifier setting of C01 in its
single-operator form.

## RW02: ShinkaEvolve: Towards open-ended and sample-efficient program evolution (Lange, Imajuku, Cetin, ICLR 2026)
Open-source, sample-efficient program evolution; a baseline orchestration for E01.

## RW03: CodeEvolve: an open source evolutionary coding agent (Assumpção et al., 2025, arXiv 2510.14150)
Open-source evolutionary coding agent compared with OpenEvolve and ShinkaEvolve.

## RW04: Random baselines for simple code problems are competitive with code evolution (Gideoni, Tang, Risi, Gal, 2025)
With the same budget, random sampling matches code evolution on simple problems: the baseline E01 must beat (C01).

## RW05: The Ladder: A reliable leaderboard for machine learning competitions (Blum and Hardt, ICML 2015)
Limits how much repeated submissions can overfit a public leaderboard; one answer to C02.

## RW06: The reusable holdout (Dwork et al., Science 2015)
Adaptive data analysis: reusing a holdout set without overfitting it. The hidden check of E01 follows its idea.

## RW07: Debate or vote: Which yields better decisions in multi-agent large language models? (Choi, Zhu, Li, NeurIPS 2025)
Majority voting accounts for most of multi-agent debate's gains (O01, C03).

## RW08: Voting or consensus? Decision-making in multi-agent debate (Kaesberg et al., ACL Findings 2025)
Compares decision protocols (majority, unanimity and others) across tasks.

## RW09: Consensus is not verification: Why crowd wisdom strategies fail for LLM truthfulness (Denisov-Blanch et al., 2026, arXiv 2603.06612)
No aggregation consistently helps when there is no ground-truth signal (O02, C03).

## RW10: How independent are large language models? (Kuai et al., 2026, arXiv 2604.07650)
Measures behavioural entanglement between LLMs and reweights verifier ensembles for it (C05).

## RW11: Weaver: Shrinking the generation-verification gap with weak verifiers (Saad-Falcon et al., NeurIPS 2025)
Combines weak verifiers without ground-truth labels by estimating each one's accuracy (C04).

## RW12: FUSE: Ensembling verifiers with zero labeled data (Lee et al., 2026, arXiv 2604.18547)
Label-free verifier ensembling that beats naive ensembles (C04).

## RW13: Incentivizing truthful language models via peer elicitation games (Chen et al., NeurIPS 2025)
Multi-task peer prediction for LLM agents (C04).

## RW14: Truthfulness despite weak supervision: Evaluating and training LLMs using peer prediction (Qiu, Carroll, Allen, ICLR 2026)
Peer prediction to evaluate and train models without a trusted expert (C04).

## RW15: A Bayesian truth serum for subjective data (Prelec, Science 2004)
Scores answers that are more common than people predict; the classic mechanism behind peer prediction.

## RW16: A solution to the single-question crowd wisdom problem (Prelec, Seung, McCoy, Nature 2017)
The "surprisingly popular" answer can beat the majority when the majority is wrong.

## RW17: Bittensor protocol: a critical and empirical analysis (Lui and Sun, 2025, arXiv 2507.02951)
How validator stake concentration lets few colluders control the scores of a decentralized ML network (C06).

## RW18: Why do multi-agent LLM systems fail? (Pan, Cemri et al., 2025)
A taxonomy of failure modes of multi-agent LLM systems; a checklist for E01 and E02.

## RW19: AI safety via debate (Irving, Christiano, Amodei, 2018, arXiv 1805.00899)
Two agents argue before a weaker judge; the scalable-oversight alternative to voting.

## RW20: Debating with more persuasive LLMs leads to more truthful answers (Khan et al., ICML 2024)
Weaker judges pick the truth more often after hearing strong debaters.
