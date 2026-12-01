# task285: Bootstrap Confidence Interval

## Description

Implement bootstrap_ci(sample: list[float], statistic: Callable[[list[float]], float], n_resamples: int = 1000, confidence: float = 0.95, rng: random.Random | None = None) -> tuple[float, float]. The function draws n_resamples resamples, each produced by one call rng.choices(sample, k=len(sample)) in order, computes statistic on each resample, sorts the n_resamples results ascending, and returns the percentile interval (lower, upper) where lower is the value at nearest rank ceil(alpha / 2 * n_resamples) and upper is the value at nearest rank ceil((1 - alpha / 2) * n_resamples), with alpha = 1 - confidence and ranks counted from 1 (rank r is index r - 1); the product is rounded to 9 decimal places before ceil so that a floating point residue such as 5.000000000000004 counts as rank 5; a rank below 1 is treated as 1. rng defaults to random.Random(0) when None, so results are reproducible. Errors: sample must be a list, so an empty sample or a tuple or other non-list raises ValueError; n_resamples must be an int that is not a bool, so n_resamples < 1, a bool, or a non-int raises ValueError; confidence not strictly between 0 and 1 raises ValueError; a non-callable statistic raises TypeError; an exception raised by statistic propagates unchanged. Also implement bootstrap_se(sample, statistic, n_resamples=1000, rng=None) -> float, the population standard deviation of the same resampled statistics (statistics.pstdev), with the same validation. Example: bootstrap_ci([1, 2, 3, 4, 5], statistics.mean, n_resamples=200, confidence=0.9, rng=random.Random(0)) returns (lower, upper) with lower < 3.0 < upper, and calling it twice with random.Random(0) gives identical tuples.

## Reference solution (src/solution.py)

```python
import math
import random
import statistics


def _resampled(sample, statistic, n_resamples, rng):
    if not isinstance(sample, list) or not sample:
        raise ValueError("sample must be a non-empty list")
    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
        raise ValueError("n_resamples must be an int >= 1")
    if not callable(statistic):
        raise TypeError("statistic must be callable")
    if rng is None:
        rng = random.Random(0)
    k = len(sample)
    return [statistic(rng.choices(sample, k=k)) for _ in range(n_resamples)]


def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
        raise ValueError("confidence must be strictly between 0 and 1")
    stats = sorted(_resampled(sample, statistic, n_resamples, rng))
    alpha = 1 - confidence
    lo_rank = max(1, math.ceil(round(alpha / 2 * n_resamples, 9)))
    hi_rank = max(1, math.ceil(round((1 - alpha / 2) * n_resamples, 9)))
    return stats[lo_rank - 1], stats[hi_rank - 1]


def bootstrap_se(sample, statistic, n_resamples: int = 1000, rng=None) -> float:
    return statistics.pstdev(_resampled(sample, statistic, n_resamples, rng))
```

## Full test suite (tests/test_solution.py)

```python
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


def test_matches_manual_percentile_computation():
    manual = random.Random(5)
    stats = sorted(statistics.mean(manual.choices(SAMPLE, k=5)) for _ in range(40))
    lo, hi = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=40, confidence=0.8, rng=random.Random(5))
    assert lo == stats[math.ceil(0.1 * 40) - 1]
    assert hi == stats[math.ceil(0.9 * 40) - 1]


def test_empty_sample_raises_value_error():
    with pytest.raises(ValueError):
        bootstrap_ci([], statistics.mean)


def test_sample_mean_inside_interval_over_seeds():
    data = [2.5, 3.1, 4.7, 5.0, 5.2, 6.8, 7.3, 9.9]
    m = statistics.mean(data)
    for seed in range(5):
        lo, hi = bootstrap_ci(data, statistics.mean, n_resamples=100, rng=random.Random(seed))
        assert lo <= m <= hi


def test_single_value_sample_gives_degenerate_interval():
    assert bootstrap_ci([4.0], statistics.mean, n_resamples=10) == (4.0, 4.0)
    assert bootstrap_se([4.0], statistics.mean, n_resamples=10) == 0.0


def test_confidence_bounds_raise_value_error():
    for bad in (0, 1, -0.5, 1.5, True):
        with pytest.raises(ValueError):
            bootstrap_ci(SAMPLE, statistics.mean, confidence=bad)


def test_default_rng_is_seed_zero():
    a = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=50)
    b = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=50, rng=random.Random(0))
    assert a == b


def test_n_resamples_and_statistic_validation():
    with pytest.raises(ValueError):
        bootstrap_ci(SAMPLE, statistics.mean, n_resamples=0)
    with pytest.raises(ValueError):
        bootstrap_ci(SAMPLE, statistics.mean, n_resamples=True)
    with pytest.raises(TypeError):
        bootstrap_ci(SAMPLE, "mean")


def test_higher_confidence_gives_wider_or_equal_interval():
    narrow = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=300, confidence=0.5, rng=random.Random(1))
    wide = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=300, confidence=0.99, rng=random.Random(1))
    assert wide[0] <= narrow[0] and narrow[1] <= wide[1]


def test_statistic_exception_propagates():
    def boom(_):
        raise ZeroDivisionError("boom")

    with pytest.raises(ZeroDivisionError):
        bootstrap_ci(SAMPLE, boom, n_resamples=3)


def test_bootstrap_se_matches_pstdev_of_resamples():
    manual = random.Random(9)
    stats = [statistics.mean(manual.choices(SAMPLE, k=5)) for _ in range(30)]
    assert bootstrap_se(SAMPLE, statistics.mean, n_resamples=30, rng=random.Random(9)) == pytest.approx(statistics.pstdev(stats))


def test_rank_floor_at_one_for_tiny_resample_counts():
    lo, hi = bootstrap_ci(SAMPLE, statistics.mean, n_resamples=1, confidence=0.95, rng=random.Random(2))
    assert lo == hi


def test_percentile_ranks_follow_the_ceil_rule_with_a_seeded_rng():
    sample = [1.0, 2.5, 4.0, 7.5, 11.0, 13.5, 20.0]
    n = 200
    rng = random.Random(11)
    stats = sorted(statistics.fmean(rng.choices(sample, k=len(sample))) for _ in range(n))
    lo, hi = math.ceil(0.025 * n), math.ceil(0.975 * n)
    assert bootstrap_ci(sample, statistics.fmean, n_resamples=n, rng=random.Random(11)) == (stats[lo - 1], stats[hi - 1])
    assert bootstrap_ci(sample, statistics.fmean, n_resamples=n, confidence=0.8, rng=random.Random(11)) == (stats[math.ceil(0.1 * n) - 1], stats[math.ceil(0.9 * n) - 1])


def test_default_resample_count_is_one_thousand_and_tuples_are_rejected():
    sample = [3, 1, 4, 1, 5, 9, 2, 6]
    assert bootstrap_ci(sample, statistics.fmean, rng=random.Random(5)) == bootstrap_ci(sample, statistics.fmean, n_resamples=1000, rng=random.Random(5))
    assert bootstrap_se(sample, statistics.fmean, rng=random.Random(5)) == bootstrap_se(sample, statistics.fmean, n_resamples=1000, rng=random.Random(5))
    with pytest.raises(ValueError):
        bootstrap_ci((1, 2, 3), statistics.fmean, rng=random.Random(5))
    with pytest.raises(ValueError):
        bootstrap_se((1, 2, 3), statistics.fmean, rng=random.Random(5))


def test_bootstrap_se_rejects_non_list_sample_and_bool_or_float_resample_count():
    with pytest.raises(ValueError):
        bootstrap_se(range(1, 6), statistics.mean, n_resamples=5)
    with pytest.raises(ValueError):
        bootstrap_se(SAMPLE, statistics.mean, n_resamples=True)
    with pytest.raises(ValueError):
        bootstrap_ci(SAMPLE, statistics.mean, n_resamples=2.0)
```
