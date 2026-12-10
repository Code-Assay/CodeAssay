import statistics
from decimal import Decimal
from fractions import Fraction

import pytest

from src.solution import RunningStats


def test_rule04_add_of_a_bool_raises_type_error():
    """Rule 4: a bool [...] raises TypeError"""
    stats = RunningStats()
    with pytest.raises(TypeError):
        stats.add(False)
    stats.add(2.5)
    with pytest.raises(TypeError):
        stats.add(True)


def test_rule05_add_of_another_type_raises_type_error():
    """Rule 5: or any other type raises TypeError"""
    stats = RunningStats()
    for value in (2 + 0j, Fraction(1, 2), Decimal("1.5"), [1.0]):
        with pytest.raises(TypeError):
            stats.add(value)


def test_rule17_merge_equals_one_accumulator_with_both_sample_sets():
    """Rule 17: merge(other: RunningStats) -> RunningStats returns a new accumulator equal to one that received both sample sets, computed with the parallel formula: n = na + nb, delta = mean_b - mean_a, mean = mean_a + delta * nb / n, m2 = m2_a + m2_b + delta * delta * na * nb / n"""
    left_values = [4.0, 8.0]
    right_values = [1.0, 3.0, 5.0, 100.0]
    left = RunningStats()
    for v in left_values:
        left.add(v)
    right = RunningStats()
    for v in right_values:
        right.add(v)
    merged = left.merge(right)
    both = left_values + right_values
    assert merged.count == 6
    assert merged.mean == pytest.approx(statistics.fmean(both))
    assert merged.variance == pytest.approx(statistics.pvariance(both))
    assert merged.sample_variance == pytest.approx(statistics.variance(both))
    one = RunningStats()
    one.add(3)
    other = RunningStats()
    other.add(7)
    pair = one.merge(other)
    assert pair.count == 2
    assert pair.mean == pytest.approx(5.0)
    assert pair.variance == pytest.approx(4.0)
    assert pair.sample_variance == pytest.approx(8.0)


def test_rule18_merge_takes_min_and_max_over_both_operands():
    """Rule 18: min and max are the smaller and larger of the two"""
    inner = RunningStats()
    for v in (5, 6):
        inner.add(v)
    outer = RunningStats()
    for v in (-2, 40):
        outer.add(v)
    merged = inner.merge(outer)
    assert merged.min == -2
    assert merged.max == 40
    low = RunningStats()
    for v in (0.5, 9.0):
        low.add(v)
    high = RunningStats()
    for v in (3.0, 12.5):
        high.add(v)
    assert low.merge(high).min == 0.5
    assert low.merge(high).max == 12.5
    assert high.merge(low).min == 0.5
    assert high.merge(low).max == 12.5


def test_rule21_merge_with_another_type_raises_type_error():
    """Rule 21: merge with an argument that is not a RunningStats raises TypeError"""
    stats = RunningStats()
    stats.add(1.5)
    stats.add(2.5)
    for other in (None, 3.5, (1.0, 2.0), "stats"):
        with pytest.raises(TypeError):
            stats.merge(other)
    with pytest.raises(TypeError):
        RunningStats().merge(None)
