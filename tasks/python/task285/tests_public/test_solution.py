import math
import random
import statistics

import pytest

from src.solution import bootstrap_ci, bootstrap_se

SAMPLE = [1, 2, 3, 4, 5]


def test_matches_manual_percentile_computation():
    manual = random.Random(5)
    stats = sorted(statistics.mean(manual.choices(SAMPLE, k=5)) for _ in range(40))
    lo, hi = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=40, confidence=0.8, rng=random.Random(5))
    assert lo == stats[math.ceil(0.1 * 40) - 1]
    assert hi == stats[math.ceil(0.9 * 40) - 1]


def test_sample_mean_inside_interval_over_seeds():
    data = [2.5, 3.1, 4.7, 5.0, 5.2, 6.8, 7.3, 9.9]
    m = statistics.mean(data)
    for seed in range(5):
        lo, hi = bootstrap_ci(data, statistics.mean, n_resamples=100, rng=random.Random(seed))
        assert lo <= m <= hi


def test_confidence_bounds_raise_value_error():
    for bad in (0, 1, -0.5, 1.5, True):
        with pytest.raises(ValueError):
            bootstrap_ci(SAMPLE, statistics.mean, confidence=bad)


def test_n_resamples_and_statistic_validation():
    with pytest.raises(ValueError):
        bootstrap_ci(SAMPLE, statistics.mean, n_resamples=0)
    with pytest.raises(ValueError):
        bootstrap_ci(SAMPLE, statistics.mean, n_resamples=True)
    with pytest.raises(TypeError):
        bootstrap_ci(SAMPLE, "mean")


def test_statistic_exception_propagates():
    def boom(_):
        raise ZeroDivisionError("boom")

    with pytest.raises(ZeroDivisionError):
        bootstrap_ci(SAMPLE, boom, n_resamples=3)


def test_rank_floor_at_one_for_tiny_resample_counts():
    lo, hi = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=1, confidence=0.95, rng=random.Random(2))
    assert lo == hi


def test_default_resample_count_is_one_thousand_and_tuples_are_rejected():
    sample = [3, 1, 4, 1, 5, 9, 2, 6]
    assert bootstrap_ci(sample, statistics.fmean, rng=random.Random(5)) == bootstrap_ci(sample, statistics.fmean, n_resamples=1000, rng=random.Random(5))
    assert bootstrap_se(sample, statistics.fmean, rng=random.Random(5)) == bootstrap_se(sample, statistics.fmean, n_resamples=1000, rng=random.Random(5))
    with pytest.raises(ValueError):
        bootstrap_ci((1, 2, 3), statistics.fmean, rng=random.Random(5))
    with pytest.raises(ValueError):
        bootstrap_se((1, 2, 3), statistics.fmean, rng=random.Random(5))
