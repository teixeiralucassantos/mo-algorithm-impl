"""Mo's algorithm - built from scratch - for answering many
range queries **offline** (all queries known in advance, answered
in any order) over a fixed array, specifically "how many distinct
values appear in `array[l:r+1]`" - a question with no simple
prefix-sum shortcut, since distinctness doesn't compose by
subtraction the way a sum does.

The trick is in the order queries are processed, not in any
single query's algorithm: queries are sorted by **block** (`l //
block_size`, with `block_size` around `sqrt(n)`), and, within the
same block, by `r` - ascending for even-indexed blocks, descending
for odd ones (the classic "boustrophedon" tie-break). A sliding
window `[current_l, current_r]` is maintained across the *entire*
sorted sequence of queries, each answered by incrementally
expanding or shrinking that window one element at a time (via
`_add`/`_remove`, which keep a running frequency count and a
running distinct-value count) rather than rebuilding it from
scratch.

Because consecutive queries after sorting tend to have nearby `l`
values (same block) and the alternating `r` direction keeps `r`
from resetting to one extreme every time a block boundary is
crossed, the total number of single-element window adjustments
across *all* queries works out to O((n + q) * sqrt(n)) rather than
O(n * q) for a naive approach - the given input never changes
underneath Mo's algorithm; only the window being counted does.
"""

from __future__ import annotations

__all__ = ["MoAlgorithm"]


class MoAlgorithm:
    """Answers offline "count of distinct values in a range"
    queries over a fixed `array`."""

    def __init__(self, array: list[int]) -> None:
        self._array = list(array)
        self._block_size = max(1, int(len(array) ** 0.5))

    def process_queries(self, queries: list[tuple[int, int]]) -> list[int]:
        """Returns the count of distinct values in
        `array[l:r+1]` for every `(l, r)` in `queries`, in the
        same order as `queries` was given."""
        n = len(self._array)
        for left, right in queries:
            if not (0 <= left <= right < n):
                raise IndexError(f"invalid range [{left}, {right}]")

        indexed_queries = list(enumerate(queries))

        def sort_key(indexed_query: tuple[int, tuple[int, int]]) -> tuple[int, int]:
            _, (left, right) = indexed_query
            block = left // self._block_size
            return (block, right if block % 2 == 0 else -right)

        indexed_queries.sort(key=sort_key)

        answers = [0] * len(queries)
        frequency: dict[int, int] = {}
        distinct_count = 0
        current_l, current_r = 0, -1

        def add(index: int) -> None:
            nonlocal distinct_count
            value = self._array[index]
            frequency[value] = frequency.get(value, 0) + 1
            if frequency[value] == 1:
                distinct_count += 1

        def remove(index: int) -> None:
            nonlocal distinct_count
            value = self._array[index]
            frequency[value] -= 1
            if frequency[value] == 0:
                distinct_count -= 1

        for query_index, (left, right) in indexed_queries:
            while current_r < right:
                current_r += 1
                add(current_r)
            while current_r > right:
                remove(current_r)
                current_r -= 1
            while current_l < left:
                remove(current_l)
                current_l += 1
            while current_l > left:
                current_l -= 1
                add(current_l)

            answers[query_index] = distinct_count

        return answers
