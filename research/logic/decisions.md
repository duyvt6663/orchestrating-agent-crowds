# Decisions

## L01: Review with DeepSeek, not Codex
- **Decision**: Council and experiment reviews use DeepSeek instead of Codex
- **Decided by**: person
- **Quote**: dont use codex for reviewer, its credit is out, use deepseek or skip the council
- **Decided at**: 2026-11-17T12:00+07:00
- **Why**: Codex's ChatGPT-plan credit was out
- **Rests on**: constraint:codex_plan_has_credit=false
- **Alternatives**: wait for Codex; skip the review
- **Scope**: harness:review
- **Status**: standing
- **Reviewed**: yes
- **Links**: N18

## L02: Members' accept/reject are the first studies' labels
- **Decision**: The first studies use our pilot agents as the crowd and members' accept/reject decisions as the labels
- **Decided by**: person
- **Quote**: (recorded in N02)
- **Decided at**: 2026-11-28T18:05+07:00
- **Why**: A member's decision is the real signal on the desk
- **Rests on**: constraint:member_accept_checks_citations=true
- **Alternatives**: hand-built labels; outside annotators
- **Scope**: project
- **Status**: standing
- **Reviewed**: yes
- **Links**: N02, N06

## L03: Accept all six seed proposals
- **Decision**: Accept all six seed proposals and fold their narrowings into C01-C06
- **Decided by**: person
- **Quote**: all accepted
- **Decided at**: 2026-11-29T09:00+07:00
- **Why**: Each narrowing read as sound
- **Rests on**: constraint:member_accept_checks_citations=true
- **Alternatives**: accept some; ask for revisions
- **Scope**: project
- **Status**: standing
- **Reviewed**: yes
- **Links**: N05, C01, C04

## L04: Hand labels are E02's answer key
- **Decision**: The agent's hand labels of misattributed citations are E02's answer key
- **Decided by**: agent
- **Agent**: claude-code
- **Quote**: (agent's own call while building E02)
- **Decided at**: 2026-11-29T10:30+07:00
- **Why**: The agent had checked them
- **Rests on**: constraint:hand_labels_correct=true
- **Alternatives**: a reviewer panel's consensus; a second person's labels
- **Scope**: experiment:E02
- **Status**: standing
- **Reviewed**: no
- **Links**: N07, N08

## L05: Wait for Codex's usage limit to reset
- **Decision**: Pause E02's Codex reviewers and schedule a wait for the limit to reset
- **Decided by**: agent
- **Agent**: claude-code
- **Quote**: (agent's own call; the owner overruled it: if we don't have codex for reviewing now pls use deepseek)
- **Decided at**: 2026-11-29T11:30+07:00
- **Why**: Keep Codex in the panel
- **Rests on**: constraint:codex_plan_has_credit=true
- **Alternatives**: DeepSeek (on dsh) in Codex's review-panel slots
- **Scope**: experiment:E02
- **Status**: reversed
- **Reviewed**: no
- **Links**: N10

## L06: E01/E03 agents run on Sonnet via the Claude subscription
- **Decision**: E01 and E03 agents run as claude -p with Sonnet
- **Decided by**: agent
- **Agent**: claude-code
- **Quote**: (harness default; the owner approved the runs: yeap, both then)
- **Decided at**: 2026-11-29T12:30+07:00
- **Why**: A strong model, and calls looked free
- **Rests on**: constraint:claude_plan_headroom_ok=true
- **Alternatives**: Haiku; DeepSeek; an API key
- **Scope**: harness:evolve
- **Status**: standing
- **Reviewed**: no
- **Links**: N09, N11, N14, N16

## L07: Score both hidden sets in one sandbox run
- **Decision**: One sandbox run scores the hidden holdout and the shifted set together
- **Decided by**: agent
- **Agent**: claude-code
- **Quote**: (harness design choice, never shown to the owner)
- **Decided at**: 2026-11-29T12:30+07:00
- **Why**: Simpler; a program that crashes anywhere fails
- **Rests on**: constraint:agent_programs_run_on_shifted_set=true
- **Alternatives**: score each hidden family separately
- **Scope**: harness:evolve
- **Status**: standing
- **Reviewed**: no
- **Links**: N20

## L08: Claude reviewers get web tools and a must-read rule
- **Decision**: Round 3 lets reviewers search and fetch the cited papers, with a rule to read each first
- **Decided by**: agent
- **Agent**: claude-code
- **Quote**: (agent's proposal; the owner said: pls proceed)
- **Decided at**: 2026-11-29T14:45+07:00
- **Why**: Expected reviewers to read the papers when told
- **Rests on**: constraint:reviewers_read_when_told=true
- **Alternatives**: put the papers' passages in the prompt
- **Scope**: experiment:E02
- **Status**: standing
- **Reviewed**: no
- **Links**: N12, N13

## L09: Remove FunSearch's name from the Weibull task
- **Decision**: The E03 task text no longer names FunSearch
- **Decided by**: agent
- **Agent**: claude-code
- **Quote**: (part of the agent's suggestion; the owner: proceed with what you suggest)
- **Decided at**: 2026-11-29T16:00+07:00
- **Why**: Stop agents recalling the published heuristic
- **Rests on**: constraint:models_do_not_recall_published_solutions=true
- **Alternatives**: a task with no published solution
- **Scope**: experiment:E03
- **Status**: standing
- **Reviewed**: no
- **Links**: N16

## L10: Test dead ends by the cost of reaching the best result
- **Decision**: C07 says dead ends lower the cost to the best result; E03 passes on 4 of 5 wins at equal tokens
- **Decided by**: both
- **Agent**: claude-code
- **Quote**: the owner asked for credit for dead ends; the agent chose this measure
- **Decided at**: 2026-11-29T16:00+07:00
- **Why**: Expected dead ends to speed the climb
- **Rests on**: C07=supported; E03=pass
- **Alternatives**: measure duplicate work instead
- **Scope**: experiment:E03
- **Status**: standing
- **Reviewed**: no
- **Links**: N15, N16, C07

## L11: Default experiment agents to DeepSeek on its own harness, dsh
- **Decision**: Experiment agents default to DeepSeek run through its own CLI harness (dsh) with shell and file tools off, never inside the Codex or Claude harness; DeepSeek also takes the review-panel slots Codex held
- **Decided by**: both
- **Agent**: claude-code
- **Quote**: the owner: can we switch those to deepseek; the agent also gave DeepSeek Codex's review-panel slots and switched dsh's tools off
- **Decided at**: 2026-11-29T19:00+07:00
- **Why**: Cheap; spares the Claude and ChatGPT plans; assumed fast enough
- **Rests on**: constraint:deepseek_fast_enough=true; constraint:openai_model_available_without_plan=false
- **Alternatives**: Haiku; an OpenAI API key
- **Scope**: project
- **Status**: standing
- **Reviewed**: no
- **Links**: N17, N18

## L12: Keep attempts as notes, an index plus notes on request
- **Decision**: Test attempts as notes: an index in the prompt, full notes on request (E04)
- **Decided by**: person
- **Quote**: we should treat nodes' content like deadends in the tree / disk ... only give the agents snippet/summary of relevant attempts
- **Decided at**: 2026-11-29T21:10+07:00
- **Why**: Expected fewer tokens and fewer repeated failures
- **Rests on**: C08=supported
- **Alternatives**: paste the top attempts and dead ends (E03)
- **Scope**: experiment:E04
- **Status**: standing
- **Reviewed**: yes
- **Links**: N19, N21, C08

## L13: Run E04 on gpt-6.2-sol at the ~$13 estimate
- **Decision**: Run E04 on gpt-6.2-sol: 5 repeats x 2 arms x 30 attempts
- **Decided by**: both
- **Agent**: claude-code
- **Quote**: the owner: build it on 6.2 sol yes; the estimate was the agent's
- **Decided at**: 2026-11-29T21:20+07:00
- **Why**: Estimated $8, then $13 after a smoke run
- **Rests on**: metric:e04_cost_usd <= 13
- **Alternatives**: DeepSeek; fewer repeats
- **Scope**: experiment:E04
- **Status**: superseded
- **Superseded by**: L14
- **Reviewed**: no
- **Links**: N21

## L14: Stop E04; turn to human-AI collaboration
- **Decision**: Stop E04 at two repeats; work on decisions that reopen (C09) and autonomy limits (C10) next
- **Decided by**: person
- **Quote**: yes, stop E04 here, let's talk about the next thing
- **Decided at**: 2026-11-30T09:00+07:00
- **Why**: E04's task is near the model's ceiling; people's attention is the scarce resource
- **Alternatives**: more E04 repeats; a harder task for agent-agent context cost (parked)
- **Scope**: project
- **Kind**: priority
- **Resurface**: E05=run
- **Status**: standing
- **Reviewed**: yes
- **Links**: N21, N22, E04, C09
