from itertools import chain, count, cycle, islice, repeat
import math

import pytest

from more_itertools.more import chunked, chunked_even


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _assert_even_chunks(chunks, original, n):
    """Assert all invariants guaranteed by chunked_even."""
    assert all(isinstance(chunk, list) for chunk in chunks)
    assert list(chain.from_iterable(chunks)) == original

    if not original:
        assert chunks == []
        return

    expected_num_chunks = math.ceil(len(original) / n)
    assert len(chunks) == expected_num_chunks

    lengths = [len(chunk) for chunk in chunks]
    assert all(1 <= length <= n for length in lengths)
    assert max(lengths) - min(lengths) <= 1
    # Full-sized chunks must precede partial-sized chunks
    assert lengths == sorted(lengths, reverse=True)


# ---------------------------------------------------------------------------
# Tests for chunked
# ---------------------------------------------------------------------------


class TestChunkedNormal:
    def test_exact_multiple(self):
        assert list(chunked([1, 2, 3, 4, 5, 6], 3)) == [[1, 2, 3], [4, 5, 6]]

    def test_exact_multiple_strict(self):
        assert list(chunked([1, 2, 3, 4, 5, 6], 3, strict=True)) == [
            [1, 2, 3],
            [4, 5, 6],
        ]

    def test_remainder(self):
        assert list(chunked([1, 2, 3, 4, 5, 6, 7, 8], 3)) == [
            [1, 2, 3],
            [4, 5, 6],
            [7, 8],
        ]

    def test_remainder_strict_raises_before_last_chunk(self):
        it = chunked([1, 2, 3, 4, 5, 6, 7, 8], 3, strict=True)
        assert next(it) == [1, 2, 3]
        assert next(it) == [4, 5, 6]
        with pytest.raises(ValueError, match=r'iterable is not divisible by n\.'):
            next(it)

    def test_remainder_strict_with_list(self):
        with pytest.raises(ValueError, match=r'iterable is not divisible by n\.'):
            list(chunked([1, 2, 3, 4, 5], 2, strict=True))

    def test_n_equals_one(self):
        assert list(chunked([1, 2, 3], 1)) == [[1], [2], [3]]
        assert list(chunked([1, 2, 3], 1, strict=True)) == [[1], [2], [3]]

    def test_n_equals_length(self):
        assert list(chunked([1, 2, 3], 3)) == [[1, 2, 3]]
        assert list(chunked([1, 2, 3], 3, strict=True)) == [[1, 2, 3]]

    def test_n_greater_than_length(self):
        assert list(chunked([1, 2], 5)) == [[1, 2]]
        with pytest.raises(ValueError, match=r'iterable is not divisible by n\.'):
            list(chunked([1, 2], 5, strict=True))

    def test_n_is_none(self):
        assert list(chunked([1, 2, 3, 4], None)) == [[1, 2, 3, 4]]

    def test_n_is_none_strict_raises(self):
        with pytest.raises(
            ValueError, match=r'n must not be None when using strict mode\.'
        ):
            chunked([1, 2, 3], None, strict=True)

    @pytest.mark.parametrize(
        'iterable,n,expected',
        [
            ([0, 1, 2, 3, 4], 2, [[0, 1], [2, 3], [4]]),
            ((1, 2, 3, 4), 2, [[1, 2], [3, 4]]),
            ('abcdefg', 3, [['a', 'b', 'c'], ['d', 'e', 'f'], ['g']]),
            (range(7), 4, [[0, 1, 2, 3], [4, 5, 6]]),
        ],
    )
    def test_various_iterable_types(self, iterable, n, expected):
        result = list(chunked(iterable, n))
        assert result == expected
        assert all(isinstance(chunk, list) for chunk in result)

    def test_falsy_elements_including_empty_list(self):
        items = [None, 0, False, '', []]
        assert list(chunked(items, 2)) == [[None, 0], [False, ''], [[]]]
        assert list(chunked([[]], 1)) == [[[]]]

    def test_laziness_consumes_only_n_per_chunk(self):
        consumed = 0

        def tracking_gen():
            nonlocal consumed
            for i in range(10):
                consumed += 1
                yield i

        it = chunked(tracking_gen(), 3)
        assert consumed == 0
        assert next(it) == [0, 1, 2]
        assert consumed == 3
        assert next(it) == [3, 4, 5]
        assert consumed == 6
        assert next(it) == [6, 7, 8]
        assert consumed == 9
        assert next(it) == [9]
        assert consumed == 10
        with pytest.raises(StopIteration):
            next(it)

    def test_mutating_yielded_chunk_does_not_affect_next(self):
        it = chunked([1, 2, 3, 4], 2)
        first = next(it)
        first.append(99)
        assert next(it) == [3, 4]


class TestChunkedEmpty:
    @pytest.mark.parametrize('strict', [False, True])
    @pytest.mark.parametrize('n', [0, 1, 3, 10])
    def test_empty_list(self, n, strict):
        assert list(chunked([], n, strict=strict)) == []

    @pytest.mark.parametrize('strict', [False, True])
    def test_empty_generator(self, strict):
        assert list(chunked((x for x in ()), 3, strict=strict)) == []

    def test_empty_with_none_n(self):
        assert list(chunked([], None)) == []

    def test_empty_with_none_n_strict_raises(self):
        with pytest.raises(
            ValueError, match=r'n must not be None when using strict mode\.'
        ):
            chunked([], None, strict=True)


class TestChunkedInvalidSizes:
    @pytest.mark.parametrize('strict', [False, True])
    def test_zero_size_yields_empty(self, strict):
        assert list(chunked([1, 2, 3, 4], 0, strict=strict)) == []

    @pytest.mark.parametrize('n', [-1, -2, -100])
    @pytest.mark.parametrize('strict', [False, True])
    @pytest.mark.parametrize('iterable', [[], [1, 2, 3]])
    def test_negative_size_raises_value_error_eagerly(self, iterable, n, strict):
        with pytest.raises(ValueError, match='n must be at least 0'):
            chunked(iterable, n, strict=strict)


class TestChunkedInfinite:
    @pytest.mark.parametrize('strict', [False, True])
    def test_count(self, strict):
        result = list(islice(chunked(count(), 3, strict=strict), 4))
        assert result == [
            [0, 1, 2],
            [3, 4, 5],
            [6, 7, 8],
            [9, 10, 11],
        ]

    def test_count_n_one(self):
        result = list(islice(chunked(count(), 1), 5))
        assert result == [[0], [1], [2], [3], [4]]

    def test_cycle(self):
        result = list(islice(chunked(cycle(['a', 'b']), 3), 3))
        assert result == [['a', 'b', 'a'], ['b', 'a', 'b'], ['a', 'b', 'a']]

    def test_repeat(self):
        it = chunked(repeat(42), 2)
        assert next(it) == [42, 42]
        assert next(it) == [42, 42]

    @pytest.mark.parametrize('strict', [False, True])
    def test_infinite_with_zero_size_terminates_empty(self, strict):
        assert list(chunked(count(), 0, strict=strict)) == []

    def test_infinite_laziness(self):
        consumed = 0

        def inf():
            nonlocal consumed
            i = 0
            while True:
                consumed += 1
                yield i
                i += 1

        it = chunked(inf(), 4)
        assert next(it) == [0, 1, 2, 3]
        assert consumed == 4
        assert next(it) == [4, 5, 6, 7]
        assert consumed == 8


# ---------------------------------------------------------------------------
# Tests for chunked_even
# ---------------------------------------------------------------------------


class TestChunkedEvenNormal:
    def test_docstring_example(self):
        assert list(chunked_even([1, 2, 3, 4, 5, 6, 7], 3)) == [
            [1, 2, 3],
            [4, 5],
            [6, 7],
        ]

    def test_exact_multiple(self):
        assert list(chunked_even([1, 2, 3, 4, 5, 6], 3)) == [[1, 2, 3], [4, 5, 6]]

    def test_n_equals_one(self):
        assert list(chunked_even([1, 2, 3, 4], 1)) == [[1], [2], [3], [4]]

    def test_n_equals_length(self):
        assert list(chunked_even([1, 2, 3], 3)) == [[1, 2, 3]]

    def test_n_greater_than_length(self):
        assert list(chunked_even([1, 2], 5)) == [[1, 2]]

    def test_single_element(self):
        assert list(chunked_even([99], 3)) == [[99]]

    @pytest.mark.parametrize(
        'length,n,expected',
        [
            (1, 2, [[0]]),
            (2, 2, [[0, 1]]),
            (3, 2, [[0, 1], [2]]),
            (4, 2, [[0, 1], [2, 3]]),
            (5, 2, [[0, 1], [2, 3], [4]]),
            (4, 3, [[0, 1], [2, 3]]),
            (5, 3, [[0, 1, 2], [3, 4]]),
            (6, 3, [[0, 1, 2], [3, 4, 5]]),
            (7, 3, [[0, 1, 2], [3, 4], [5, 6]]),
            (8, 3, [[0, 1, 2], [3, 4, 5], [6, 7]]),
            (9, 3, [[0, 1, 2], [3, 4, 5], [6, 7, 8]]),
            (5, 4, [[0, 1, 2], [3, 4]]),
            (6, 4, [[0, 1, 2], [3, 4, 5]]),
            (7, 4, [[0, 1, 2, 3], [4, 5, 6]]),
            (9, 4, [[0, 1, 2], [3, 4, 5], [6, 7, 8]]),
            (10, 4, [[0, 1, 2, 3], [4, 5, 6], [7, 8, 9]]),
            (11, 4, [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10]]),
            (13, 5, [[0, 1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]),
        ],
    )
    def test_exact_distributions(self, length, n, expected):
        assert list(chunked_even(range(length), n)) == expected

    @pytest.mark.parametrize('n', range(1, 7))
    def test_invariants_across_buffer_boundaries(self, n):
        min_buffer = (n - 1) * (n - 2)
        max_length = min_buffer + 3 * n + 2
        for length in range(1, max_length):
            original = list(range(length))
            chunks = list(chunked_even(original, n))
            _assert_even_chunks(chunks, original, n)

    @pytest.mark.parametrize(
        'iterable,n,expected',
        [
            (list(range(7)), 3, [[0, 1, 2], [3, 4], [5, 6]]),
            ((1, 2, 3, 4, 5), 3, [[1, 2, 3], [4, 5]]),
            ('abcdefg', 3, [['a', 'b', 'c'], ['d', 'e'], ['f', 'g']]),
        ],
    )
    def test_various_iterable_types(self, iterable, n, expected):
        result = list(chunked_even(iterable, n))
        assert result == expected
        assert all(isinstance(chunk, list) for chunk in result)

    def test_falsy_elements_including_empty_list(self):
        items = [None, 0, False, '', []]
        assert list(chunked_even(items, 3)) == [[None, 0, False], ['', []]]

    def test_mutating_yielded_chunk_does_not_affect_next(self):
        it = chunked_even([1, 2, 3, 4, 5, 6], 2)
        first = next(it)
        first.append(99)
        assert next(it) == [3, 4]
        assert next(it) == [5, 6]


class TestChunkedEvenEmpty:
    @pytest.mark.parametrize('n', [0, 1, 2, 3, 5, 10])
    def test_empty_list(self, n):
        assert list(chunked_even([], n)) == []

    @pytest.mark.parametrize('n', [0, 1, 3, 10])
    def test_empty_generator(self, n):
        assert list(chunked_even((x for x in ()), n)) == []

    def test_empty_tuple_and_range(self):
        assert list(chunked_even((), 3)) == []
        assert list(chunked_even(range(0), 3)) == []


class TestChunkedEvenInvalidSizes:
    def test_zero_size_yields_empty(self):
        assert list(chunked_even([1, 2, 3, 4, 5], 0)) == []

    @pytest.mark.parametrize('n', [-1, -2, -100])
    @pytest.mark.parametrize('iterable', [[], [1, 2, 3]])
    def test_negative_size_raises_value_error(self, iterable, n):
        with pytest.raises(ValueError, match='n must be at least 0'):
            list(chunked_even(iterable, n))


class TestChunkedEvenInfinite:
    @pytest.mark.parametrize('n', [1, 2, 3, 5])
    def test_count(self, n):
        num_chunks = 4
        result = list(islice(chunked_even(count(), n), num_chunks))
        expected = [list(range(i * n, (i + 1) * n)) for i in range(num_chunks)]
        assert result == expected

    def test_cycle(self):
        result = list(islice(chunked_even(cycle(['a', 'b']), 3), 3))
        assert result == [['a', 'b', 'a'], ['b', 'a', 'b'], ['a', 'b', 'a']]

    def test_repeat(self):
        it = chunked_even(repeat('x'), 4)
        assert next(it) == ['x', 'x', 'x', 'x']
        assert next(it) == ['x', 'x', 'x', 'x']

    def test_infinite_with_zero_size_terminates_empty(self):
        assert list(chunked_even(count(), 0)) == []

    def test_infinite_with_negative_size_raises(self):
        with pytest.raises(ValueError, match='n must be at least 0'):
            next(chunked_even(count(), -1))

    def test_infinite_streaming_bounded_consumption(self):
        consumed = 0

        def inf():
            nonlocal consumed
            i = 0
            while True:
                consumed += 1
                yield i
                i += 1

        n = 4
        min_buffer = (n - 1) * (n - 2)
        it = chunked_even(inf(), n)
        assert next(it) == [0, 1, 2, 3]
        assert consumed == min_buffer + n + 1
        assert next(it) == [4, 5, 6, 7]
        assert consumed == min_buffer + 2 * n + 1
