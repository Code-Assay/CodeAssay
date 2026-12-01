import random
import statistics

import pytest

from src.solution import RunningStats


def filled(values):
    stats = RunningStats()
    for v in values:
        stats.add(v)
    return stats


def test_worked_example_from_description():
    stats = filled([2, 4, 4, 4, 5, 5, 7, 9])
    assert stats.count == 8
    assert stats.mean == 5.0
    assert stats.variance == 4.0
    assert stats.std == 2.0
    assert stats.sample_variance == pytest.approx(32 / 7)
    assert stats.min == 2
    assert stats.max == 9


def test_empty_accumulator_values():
    stats = RunningStats()
    assert stats.count == 0
    assert stats.variance == 0.0
    assert stats.std == 0.0
    assert stats.sample_variance is None


def test_mean_of_empty_raises_value_error():
    with pytest.raises(ValueError):
        RunningStats().mean


def test_no_list_of_samples_is_kept():
    rng = random.Random(1)
    stats = filled([rng.gauss(0, 1) for _ in range(10_000)])
    stored = list(getattr(stats, "__dict__", {}).values())
    for cls in type(stats).__mro__:
        slots = getattr(cls, "__slots__", ())
        for name in ((slots,) if isinstance(slots, str) else slots):
            if name not in ("__dict__", "__weakref__") and hasattr(stats, name):
                stored.append(getattr(stats, name))
    for value in stored:
        assert not isinstance(value, (list, tuple, set, dict, bytearray))
    assert stats.count == 10_000


def test_min_and_max_of_empty_raise_value_error():
    with pytest.raises(ValueError):
        RunningStats().min
    with pytest.raises(ValueError):
        RunningStats().max


def test_merge_returns_new_object_and_leaves_operands_unchanged():
    left = filled([1, 2, 3])
    empty = RunningStats()
    merged = left.merge(empty)
    assert merged is not left and merged is not empty
    assert merged.count == 3 and merged.mean == 2.0 and merged.variance == pytest.approx(2 / 3)
    assert left.count == 3 and empty.count == 0
    other_way = empty.merge(left)
    assert other_way.count == 3 and other_way.min == 1 and other_way.max == 3
    assert empty.merge(RunningStats()).count == 0
