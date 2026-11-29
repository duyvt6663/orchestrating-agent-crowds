# Figures

## F01: Diverse reviewers, weighted by learned reliability, catch planted errors a majority vote misses
- **Kind**: bars
- **Status**: final
- **Image**: evidence/figures/F01.svg
- **Source**: evidence/figures/F01.figure.json
- **Shows**: E02
- **Caption**: Planted citation errors caught, of 17. The API model and DeepSeek catch most; Sonnet and Haiku pass most of them, so a plain majority catches 7 while Dawid-Skene, which learns whom to trust without labels, catches 10.

## F02: Seeing other attempts is what lets agents beat best fit
- **Kind**: bars
- **Status**: final
- **Image**: evidence/figures/F02.svg
- **Source**: evidence/figures/F02.figure.json
- **Shows**: E03
- **Caption**: Attempts, of 150 per arm, that beat best fit on the visible check. Blind agents almost never do; agents that see the top attempts do about half the time.

## F03: Showing dead ends cuts repeated failures
- **Kind**: bars
- **Status**: final
- **Image**: evidence/figures/F03.svg
- **Source**: evidence/figures/F03.figure.json
- **Shows**: E03
- **Caption**: Attempts, of 150 per arm, that repeat the score of an earlier attempt that did not help. Adding dead-end notes cuts repeats from 55 to 34 against the archive alone.

## F04: Two loops carry the evidence so far: building on the record, and a mixed review
- **Kind**: diagram
- **Status**: final
- **Image**: evidence/figures/f04-loops.svg
- **Source**: evidence/figures/F04.figures.mjs
- **Shows**: E01, E02, E03, E04, C01, C05, C08
- **Caption**: Agents that read the shared record of attempts beat best fit 80 times in 150 against 5 for blind agents, and dead-end notes cut repeated failures from 55 to 34 (T03, E03). Claims go to reviewers from three providers, whose errors overlap far less than one provider's (0.32 against 0.73, T02); a vote weighted by reliability learned without labels catches 10 of 17 planted errors where a majority catches 7 (T01). E04 now tests keeping the record as an index of notes opened on request.
