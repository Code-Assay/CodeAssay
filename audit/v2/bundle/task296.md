# task296: Knapsack with Item Reconstruction

## Description

Implement knapsack(items: list[tuple[str, int, int]], capacity: int) -> tuple[int, list[str]] that solves the 0/1 knapsack problem over (name, weight, value) triples by dynamic programming over capacities and returns the best total value together with the names of the chosen items in input order. Among selections that reach the best value, the one with the smallest total weight wins; among those, the one whose set of chosen input indices is lexicographically smallest wins (so index 0 is preferred over index 1 when everything else is equal). Items with weight 0 and value greater than 0 are always chosen; an item heavier than capacity is never chosen; an item with value 0 is never chosen. Errors raise ValueError: capacity < 0, a negative weight, a negative value, a duplicate name, or an item that is not a (str, int, int) triple with non-bool ints. capacity 0 chooses only zero-weight items. An empty items list returns (0, []). Example: knapsack([('a', 1, 1), ('b', 3, 4), ('c', 4, 5), ('d', 5, 7)], 7) == (9, ['b', 'c']) with total weight 7, and knapsack([('a', 2, 3), ('b', 2, 3), ('c', 4, 6)], 4) == (6, ['a', 'b']) because the pair a and b ties with c on value and weight and has the smaller index set.

## Reference solution (src/solution.py)

```python
def _check(items, capacity) -> None:
    if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0:
        raise ValueError("capacity must be a non-negative int")
    names = set()
    for item in items:
        if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
                or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
            raise ValueError("each item must be a (str, int, int) triple")
        if item[1] < 0 or item[2] < 0:
            raise ValueError("weights and values must be non-negative")
        if item[0] in names:
            raise ValueError(f"duplicate name: {item[0]!r}")
        names.add(item[0])


def knapsack(items: list, capacity: int) -> tuple:
    _check(items, capacity)
    n = len(items)
    # best[c] = (value, -weight, chosen index tuple as a negative-lex key) with a plain
    # tuple ordering so that max() applies the tie rules: value up, weight down,
    # earlier indices preferred.
    empty = (0, 0, ())
    best = [empty] * (capacity + 1)
    for i in range(n - 1, -1, -1):
        name, weight, value = items[i]
        if value == 0 or weight > capacity:
            continue
        for c in range(capacity, weight - 1, -1):
            without = best[c]
            base = best[c - weight]
            with_item = (base[0] + value, base[1] - weight, (i,) + base[2])
            if _better(with_item, without):
                best[c] = with_item
        if weight == 0:
            for c in range(capacity + 1):
                base = best[c]
                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
    value, neg_weight, chosen = best[capacity]
    return value, [items[i][0] for i in sorted(chosen)]


def _better(a: tuple, b: tuple) -> bool:
    if a[0] != b[0]:
        return a[0] > b[0]
    if a[1] != b[1]:
        return a[1] > b[1]
    return a[2] < b[2]
```

## Full test suite (tests/test_solution.py)

```python
import itertools
import random

import pytest

from src.solution import knapsack


def brute(items, capacity):
    best = None
    for mask in itertools.product((0, 1), repeat=len(items)):
        chosen = [i for i, m in enumerate(mask) if m]
        w = sum(items[i][1] for i in chosen)
        v = sum(items[i][2] for i in chosen)
        if w > capacity or any(items[i][2] == 0 for i in chosen):
            continue
        key = (-v, w, tuple(chosen))
        if best is None or key < best[0]:
            best = (key, v, [items[i][0] for i in chosen])
    return best[1], best[2]


def test_worked_examples():
    assert knapsack([("a", 1, 1), ("b", 3, 4), ("c", 4, 5), ("d", 5, 7)], 7) == (9, ["b", "c"])
    assert knapsack([("a", 2, 3), ("b", 2, 3), ("c", 4, 6)], 4) == (6, ["a", "b"])


def test_single_item_fits_or_not():
    assert knapsack([("x", 5, 10)], 5) == (10, ["x"])
    assert knapsack([("x", 6, 10)], 5) == (0, [])


def test_negative_capacity_raises_value_error():
    with pytest.raises(ValueError):
        knapsack([("x", 1, 1)], -1)


def test_smaller_weight_wins_on_equal_value():
    assert knapsack([("heavy", 5, 8), ("light", 3, 8)], 5) == (8, ["light"])


def test_zero_weight_items_always_chosen_and_zero_value_never():
    assert knapsack([("free", 0, 2), ("junk", 1, 0), ("pay", 3, 4)], 3) == (6, ["free", "pay"])
    assert knapsack([("free", 0, 2)], 0) == (2, ["free"])


def test_invalid_items_raise_value_error():
    for bad in ([("a", -1, 1)], [("a", 1, -1)], [("a", 1, 1), ("a", 2, 2)], [("a", 1)], [(1, 1, 1)], [("a", True, 1)]):
        with pytest.raises(ValueError):
            knapsack(bad, 5)


def test_matches_brute_force_on_random_instances():
    rng = random.Random(6)
    for _ in range(60):
        n = rng.randint(1, 8)
        items = [(f"i{k}", rng.randint(0, 6), rng.randint(0, 9)) for k in range(n)]
        capacity = rng.randint(0, 12)
        assert knapsack(items, capacity) == brute(items, capacity)


def test_empty_items_and_capacity_zero():
    assert knapsack([], 10) == (0, [])
    assert knapsack([("a", 1, 5)], 0) == (0, [])


def test_names_returned_in_input_order():
    value, names = knapsack([("z", 1, 1), ("y", 1, 1), ("x", 1, 1)], 3)
    assert value == 3
    assert names == ["z", "y", "x"]


def test_lexicographic_tie_break_prefers_earlier_indices():
    items = [("a", 1, 2), ("b", 1, 2), ("c", 1, 2), ("d", 1, 2)]
    assert knapsack(items, 2) == (4, ["a", "b"])


def test_bool_capacity_rejected():
    with pytest.raises(ValueError):
        knapsack([("a", 1, 1)], True)


def test_larger_instance_is_correct_and_fast():
    rng = random.Random(1)
    items = [(f"i{k}", rng.randint(1, 30), rng.randint(1, 100)) for k in range(60)]
    value, names = knapsack(items, 200)
    chosen = [it for it in items if it[0] in names]
    assert sum(w for _, w, _ in chosen) <= 200
    assert sum(v for _, _, v in chosen) == value
```
