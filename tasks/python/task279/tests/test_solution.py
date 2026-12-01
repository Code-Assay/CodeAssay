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


def test_merge_of_two_small_streams_matches_direct_computation():
    merged = filled([1, 2, 3]).merge(filled([10, 20]))
    both = [1, 2, 3, 10, 20]
    assert merged.count == 5
    assert merged.mean == pytest.approx(statistics.mean(both))
    assert merged.variance == pytest.approx(statistics.pvariance(both))
    assert merged.sample_variance == pytest.approx(statistics.variance(both))
    assert merged.min == 1
    assert merged.max == 20


def test_empty_accumulator_values():
    stats = RunningStats()
    assert stats.count == 0
    assert stats.variance == 0.0
    assert stats.std == 0.0
    assert stats.sample_variance is None


def test_single_element():
    stats = filled([-3.5])
    assert stats.count == 1
    assert stats.mean == -3.5
    assert stats.variance == 0.0
    assert stats.sample_variance is None
    assert stats.min == -3.5
    assert stats.max == -3.5


def test_mean_of_empty_raises_value_error():
    with pytest.raises(ValueError):
        RunningStats().mean


def test_add_non_number_raises_type_error():
    stats = RunningStats()
    with pytest.raises(TypeError):
        stats.add("4")
    with pytest.raises(TypeError):
        stats.add(True)
    with pytest.raises(TypeError):
        stats.add(None)
    assert stats.count == 0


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


def test_merge_of_two_large_streams_matches_direct_computation():
    rng = random.Random(7)
    a = [rng.uniform(-100, 100) for _ in range(10_000)]
    b = [rng.gauss(50, 5) for _ in range(10_000)]
    merged = filled(a).merge(filled(b))
    both = a + b
    assert merged.count == 20_000
    assert abs(merged.mean - statistics.fmean(both)) < 1e-9
    assert abs(merged.variance - statistics.pvariance(both)) < 1e-9
    assert abs(merged.sample_variance - statistics.variance(both)) < 1e-9
    assert merged.min == min(both)
    assert merged.max == max(both)


def test_min_and_max_of_empty_raise_value_error():
    with pytest.raises(ValueError):
        RunningStats().min
    with pytest.raises(ValueError):
        RunningStats().max


def test_sample_variance_boundary_at_count_two():
    stats = filled([1])
    assert stats.sample_variance is None
    stats.add(3)
    assert stats.sample_variance == 2.0
    assert stats.variance == 1.0
    assert stats.std == 1.0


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


def test_merge_with_non_accumulator_raises_type_error():
    with pytest.raises(TypeError):
        filled([1]).merge([1, 2])
