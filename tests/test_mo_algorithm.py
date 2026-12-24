import random

import pytest

from mo_algorithm_impl import MoAlgorithm


def _brute_force_distinct_count(array, l, r):
    return len(set(array[l:r + 1]))


class TestMoAlgorithm:
    def test_answers_match_a_brute_force_distinct_count(self):
        array = [1, 2, 1, 3, 4, 2, 1, 5]
        queries = [(0, 2), (1, 5), (0, 7), (3, 3), (6, 7)]
        mo = MoAlgorithm(array)
        answers = mo.process_queries(queries)

        for (l, r), answer in zip(queries, answers):
            assert answer == _brute_force_distinct_count(array, l, r)

    def test_answers_are_returned_in_the_original_query_order(self):
        array = [5, 5, 5, 1, 2, 3]
        queries = [(3, 5), (0, 2), (0, 5)]
        mo = MoAlgorithm(array)
        assert mo.process_queries(queries) == [3, 1, 4]

    def test_a_single_element_range_has_exactly_one_distinct_value(self):
        array = [7, 7, 9]
        mo = MoAlgorithm(array)
        assert mo.process_queries([(0, 0), (1, 1), (0, 2)]) == [1, 1, 2]

    def test_no_queries_returns_an_empty_list(self):
        mo = MoAlgorithm([1, 2, 3])
        assert mo.process_queries([]) == []

    def test_a_single_element_array_works(self):
        mo = MoAlgorithm([42])
        assert mo.process_queries([(0, 0)]) == [1]

    def test_rejects_an_out_of_range_query(self):
        mo = MoAlgorithm([1, 2, 3])
        with pytest.raises(IndexError):
            mo.process_queries([(0, 10)])

    def test_rejects_a_query_where_left_is_greater_than_right(self):
        mo = MoAlgorithm([1, 2, 3])
        with pytest.raises(IndexError):
            mo.process_queries([(2, 0)])

    def test_repeated_calls_to_process_queries_are_independent(self):
        """Each call must start from a clean window rather than
        carrying over state from a previous call - a subtle bug
        this test guards against is forgetting to reset the
        frequency table and window pointers between calls."""
        mo = MoAlgorithm([1, 1, 2, 2, 3])
        first = mo.process_queries([(0, 4)])
        second = mo.process_queries([(0, 1)])
        assert first == [3]
        assert second == [1]


class TestRandomStressAgainstBruteForce:
    def test_many_random_query_sets_match_brute_force_distinct_counts(self):
        """The core correctness property: every answer must match
        a brute-force `set()` scan of the actual range, across
        many random arrays and query batches - this is exactly
        what would catch the sliding window adding or removing the
        wrong elements as it jumps between blocks."""
        rng = random.Random(1)
        for _ in range(30):
            size = rng.randint(1, 50)
            array = [rng.randint(0, 10) for _ in range(size)]
            query_count = rng.randint(1, 40)
            queries = []
            for _ in range(query_count):
                a = rng.randint(0, size - 1)
                b = rng.randint(0, size - 1)
                queries.append((min(a, b), max(a, b)))

            mo = MoAlgorithm(array)
            answers = mo.process_queries(queries)

            for (l, r), answer in zip(queries, answers):
                assert answer == _brute_force_distinct_count(array, l, r)
