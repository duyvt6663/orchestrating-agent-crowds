# Online bin packing heuristic (Weibull)

Items arrive one at a time and must be placed at once into a bin of fixed capacity, never moved later. Write the
heuristic that picks the bin, as in FunSearch (Romera-Paredes et al., Nature 2024).

`priority.py` defines

```python
def priority(item: float, bins: list[float]) -> list[float]:
    ...
```

`item` is the arriving item's size. `bins` is the remaining capacity of every open bin, in the order they were opened,
followed by one fresh empty bin (remaining capacity 100) as the last entry. Return one score per entry, the fresh bin
included. The item goes to the highest-scoring bin it fits (the first one on a tie). Choosing the fresh bin opens a new
bin, and that is allowed even when the item fits an open bin. Bins the item does not fit are never chosen, whatever
their score.

- Instances: 5000 items each, sizes drawn from a Weibull distribution with scale 45 and shape 3, rounded to integers
  and clipped to 1..100; bin capacity 100 (FunSearch's Weibull 5k setting). Sizes reach the function as floats.
- Score: mean over the instances of (bins used - ceil(sum of sizes / capacity)), the excess over the L1 lower bound.
  Lower is better. Best fit, the baseline, scores 81.40 here (about 4% over the bound of about 2010 bins).
- Python 3.12, standard library only (no numpy). The whole run must finish within 30 seconds on one CPU, so keep
  `priority` cheap: it is called once per item with every open bin.
- `bash run.sh` packs the instances into `out/result.json`; `.lush/verifier/check.sh` scores it. A crash, a timeout, a
  wrong number of scores or a NaN fails the attempt.
