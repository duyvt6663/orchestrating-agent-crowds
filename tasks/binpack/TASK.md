# Online bin packing heuristic

Items arrive one at a time and must be placed at once into a bin of fixed capacity, never moved later. Write the
heuristic that picks the bin, as in FunSearch (Romera-Paredes et al., Nature 2024).

`priority.py` defines

```python
def priority(item: float, bins: list[float]) -> list[float]:
    ...
```

`item` is the arriving item's size and `bins` the remaining capacity of every open bin, in the order they were opened.
Return one score per bin. The item goes to the highest-scoring bin it fits (the first one on a tie); when it fits no
open bin, it opens a new bin. Bins the item does not fit are never chosen, whatever their score.

- Instances: 500 items, sizes uniform on the integers 20..100, bin capacity 150 (OR-Library style). Sizes reach the
  function as floats.
- Score: mean over the instances of (bins used - ceil(sum of sizes / capacity)), the excess over the L1 lower bound.
  Lower is better. Best fit, the baseline, scores about 10.
- Python 3.12, standard library only (no numpy). The whole run must finish within 30 seconds on one CPU, so keep
  `priority` cheap: it is called once per item with every open bin.
- `bash run.sh` packs the instances into `out/result.json`; `.lush/verifier/check.sh` scores it. A crash, a timeout, a
  wrong number of scores or a NaN fails the attempt.
