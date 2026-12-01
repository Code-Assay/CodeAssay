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
