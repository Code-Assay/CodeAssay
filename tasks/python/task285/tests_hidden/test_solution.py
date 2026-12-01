import math
import random
import statistics

import pytest

from src.solution import bootstrap_ci, bootstrap_se

SAMPLE = [1, 2, 3, 4, 5]


def test_worked_example_and_reproducibility():
    a = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=200, confidence=0.9, rng=random.Random(0))
    b = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=200, confidence=0.9, rng=random.Random(0))
    assert a == b
    assert a[0] < 3.0 < a[1]


def test_empty_sample_raises_value_error():
    with pytest.raises(ValueError):
        bootstrap_ci([], statistics.mean)


def test_single_value_sample_gives_degenerate_interval():
    assert bootstrap_ci([4.0], statistics.mean, n_resamples=10) == (4.0, 4.0)
    assert bootstrap_se([4.0], statistics.mean, n_resamples=10) == 0.0


def test_default_rng_is_seed_zero():
    a = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=50)
    b = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=50, rng=random.Random(0))
    assert a == b


def test_higher_confidence_gives_wider_or_equal_interval():
    narrow = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=300, confidence=0.5, rng=random.Random(1))
    wide = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=300, confidence=0.99, rng=random.Random(1))
    assert wide[0] <= narrow[0] and narrow[1] <= wide[1]


def test_bootstrap_se_matches_pstdev_of_resamples():
    manual = random.Random(9)
    stats = [statistics.mean(manual.choices(SAMPLE, k=5)) for _ in range(30)]
    assert bootstrap_se(SAMPLE, statistics.mean, n_resamples=30, rng=random.Random(9)) == pytest.approx(statistics.pstdev(stats))


def test_percentile_ranks_follow_the_ceil_rule_with_a_seeded_rng():
    sample = [1.0, 2.5, 4.0, 7.5, 11.0, 13.5, 20.0]
    n = 200
    rng = random.Random(11)
    stats = sorted(statistics.fmean(rng.choices(sample, k=len(sample))) for _ in range(n))
    lo, hi = math.ceil(0.025 * n), math.ceil(0.975 * n)
    assert bootstrap_ci(sample, statistics.fmean, n_resamples=n, rng=random.Random(11)) == (stats[lo - 1], stats[hi - 1])
    assert bootstrap_ci(sample, statistics.fmean, n_resamples=n, confidence=0.8, rng=random.Random(11)) == (stats[math.ceil(0.1 * n) - 1], stats[math.ceil(0.9 * n) - 1])


def test_bootstrap_se_rejects_non_list_sample_and_bool_or_float_resample_count():
    with pytest.raises(ValueError):
        bootstrap_se(range(1, 6), statistics.mean, n_resamples=5)
    with pytest.raises(ValueError):
        bootstrap_se(SAMPLE, statistics.mean, n_resamples=True)
    with pytest.raises(ValueError):
        bootstrap_ci(SAMPLE, statistics.mean, n_resamples=2.0)
