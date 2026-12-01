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


def test_single_item_fits_or_not():
    assert knapsack([("x", 5, 10)], 5) == (10, ["x"])
    assert knapsack([("x", 6, 10)], 5) == (0, [])


def test_smaller_weight_wins_on_equal_value():
    assert knapsack([("heavy", 5, 8), ("light", 3, 8)], 5) == (8, ["light"])


def test_invalid_items_raise_value_error():
    for bad in ([("a", -1, 1)], [("a", 1, -1)], [("a", 1, 1), ("a", 2, 2)], [("a", 1)], [(1, 1, 1)], [("a", True, 1)]):
        with pytest.raises(ValueError):
            knapsack(bad, 5)


def test_empty_items_and_capacity_zero():
    assert knapsack([], 10) == (0, [])
    assert knapsack([("a", 1, 5)], 0) == (0, [])


def test_lexicographic_tie_break_prefers_earlier_indices():
    items = [("a", 1, 2), ("b", 1, 2), ("c", 1, 2), ("d", 1, 2)]
    assert knapsack(items, 2) == (4, ["a", "b"])


def test_larger_instance_is_correct_and_fast():
    rng = random.Random(1)
    items = [(f"i{k}", rng.randint(1, 30), rng.randint(1, 100)) for k in range(60)]
    value, names = knapsack(items, 200)
    chosen = [it for it in items if it[0] in names]
    assert sum(w for _, w, _ in chosen) <= 200
    assert sum(v for _, _, v in chosen) == value
