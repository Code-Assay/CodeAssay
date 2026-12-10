import random
import statistics

import pytest

from src.solution import bootstrap_ci

VALUES = [2.0, 3.5, 5.0, 8.5, 12.0, 14.5, 21.0, 30.5]


def sorted_means(n, seed):
    """The sorted means of n resamples of VALUES, drawn as the description says."""
    rng = random.Random(seed)
    return sorted(statistics.fmean(rng.choices(VALUES, k=len(VALUES))) for _ in range(n))


def test_rule07_lower_rank_is_rounded_up():
    """Rule 07: lower is the value at nearest rank ceil(alpha / 2 * n_resamples)"""
    # products 1.5, 12.5 and 2.5 give the ranks 2, 13 and 3
    for n, confidence, rank in ((30, 0.9, 2), (50, 0.5, 13), (25, 0.8, 3)):
        lower, _ = bootstrap_ci(VALUES, statistics.fmean, n_resamples=n, confidence=confidence, rng=random.Random(21))
        assert lower == sorted_means(n, 21)[rank - 1]


def test_rule08_upper_rank_is_rounded_up():
    """Rule 08: upper is the value at nearest rank ceil((1 - alpha / 2) * n_resamples)"""
    # products 28.5, 37.5 and 22.5 give the ranks 29, 38 and 23
    for n, confidence, rank in ((30, 0.9, 29), (50, 0.5, 38), (25, 0.8, 23)):
        _, upper = bootstrap_ci(VALUES, statistics.fmean, n_resamples=n, confidence=confidence, rng=random.Random(21))
        assert upper == sorted_means(n, 21)[rank - 1]


def test_rule12_rank_below_one_is_treated_as_one():
    """Rule 12: a rank below 1 is treated as 1"""
    # alpha / 2 * n_resamples is about 1e-11, far below one rank
    lower, _ = bootstrap_ci(VALUES, statistics.fmean, n_resamples=20, confidence=0.999999999999, rng=random.Random(4))
    assert lower == sorted_means(20, 4)[0]


def test_rule14_empty_sample_raises_value_error():
    """Rule 14: an empty sample [...] raises ValueError"""
    with pytest.raises(ValueError):
        bootstrap_ci([], len, n_resamples=5, rng=random.Random(3))
    with pytest.raises(ValueError):
        bootstrap_ci([], sum)


def test_rule15_tuple_sample_raises_value_error():
    """Rule 15: or a tuple [...] raises ValueError"""
    with pytest.raises(ValueError):
        bootstrap_ci((2.0, 4.0, 6.0, 8.0), statistics.fmean, n_resamples=5)
    with pytest.raises(ValueError):
        bootstrap_ci((7,), max, n_resamples=3, rng=random.Random(2))


def test_rule17_resample_count_below_one_raises_value_error():
    """Rule 17: n_resamples < 1 [...] raises ValueError"""
    for n in (0, -1, -50):
        with pytest.raises(ValueError):
            bootstrap_ci(VALUES, statistics.fmean, n_resamples=n)


def test_rule20_confidence_outside_the_open_interval_raises_value_error():
    """Rule 20: confidence not strictly between 0 and 1 raises ValueError"""
    for confidence in (0.0, 1.0, -0.25, 1.25, 7):
        with pytest.raises(ValueError):
            bootstrap_ci(VALUES, statistics.fmean, n_resamples=10, confidence=confidence)


def test_rule21_statistic_that_is_not_callable_raises_type_error():
    """Rule 21: a non-callable statistic raises TypeError"""
    for statistic in (None, 3.5, "median", [statistics.fmean]):
        with pytest.raises(TypeError):
            bootstrap_ci(VALUES, statistic, n_resamples=10)


def test_rule22_exception_of_statistic_propagates_unchanged():
    """Rule 22: an exception raised by statistic propagates unchanged"""

    class Broken(Exception):
        pass

    error = Broken("no statistic")

    def failing(values):
        raise error

    with pytest.raises(Broken) as caught:
        bootstrap_ci(VALUES, failing, n_resamples=4, rng=random.Random(1))
    assert caught.value is error

    def missing(values):
        return {}["median"]

    with pytest.raises(KeyError):
        bootstrap_ci(VALUES, missing, n_resamples=4)
