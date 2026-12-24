# mo-algorithm-impl

Mo's algorithm - built entirely from scratch - for answering many
"how many distinct values appear in `array[l:r+1]`" range queries
**offline** (all queries known in advance) in roughly
O((n + q) * sqrt(n)) total, far better than re-scanning each
range from scratch.

## Decisions worth knowing

- **Distinct-count has no prefix-sum shortcut**, unlike a plain
  range sum - `distinct(0, r) - distinct(0, l-1)` is not a valid
  way to compute `distinct(l, r)`, since a value might appear on
  both sides of the split. That is exactly the kind of query
  Mo's algorithm targets.
- **The trick is entirely in the order queries are processed**:
  sorted by block (`l // sqrt(n)`, with ties on `r` - ascending for
  even-indexed blocks, descending for odd ones, the classic
  "boustrophedon" tie-break), then answered by sliding one shared
  window `[current_l, current_r]` across the whole sorted sequence,
  expanding or shrinking it one element at a time via `_add`/
  `_remove` rather than rebuilding it per query.
- **The alternating `r` direction is what keeps the total
  movement low** - without it, `r` would reset to one extreme
  every time a new block starts, costing O(n) per block transition
  instead of letting consecutive same-block queries reuse most of
  the window.
- **A frequency dict plus a running distinct-count** is all the
  window state needed: `_add` increments a value's frequency and
  bumps the distinct count only when that value's frequency goes
  from 0 to 1; `_remove` is the mirror image.

## Usage

```python
from mo_algorithm_impl import MoAlgorithm

readings = [3, 3, 7, 7, 7, 2, 9, 3, 3, 1]
mo = MoAlgorithm(readings)
mo.process_queries([(0, 4), (5, 9), (0, 9)])  # -> [2, 4, 5]
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: a sensor-readings
distinct-levels-per-window analytics scenario, an answer-ordering
test (answers come back in the original query order, not sorted
order), a repeated-calls-are-independent test, and 30 random
trials (arrays up to 50 elements, up to 40 queries each) matched
against a brute-force `set()` scan.

- `test_many_random_query_sets_match_brute_force_distinct_counts`
  is the strongest available correctness check - confirming every
  answer matches a brute-force scan across many random arrays and
  query batches, which is exactly what would catch the sliding
  window adding or removing the wrong element as it jumps between
  blocks.

## Known limitations

- Only "count of distinct values in a range" is implemented; a
  different Mo's-algorithm application (e.g. "frequency of the
  most common value") would need a different `_add`/`_remove`
  pair but the same block-sorting machinery.
- This is an **offline** technique: all queries must be known
  before any is answered, and there is no way to answer a new
  query against an already-processed batch without reprocessing.
