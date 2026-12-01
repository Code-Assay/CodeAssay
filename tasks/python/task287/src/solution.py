import math
import random


def _check_points(points) -> None:
    if not isinstance(points, list) or not points:
        raise ValueError("points must be a non-empty list")
    for p in points:
        if (not isinstance(p, tuple) or len(p) != 2
                or any(isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c) for c in p)):
            raise ValueError("each point must be a pair of finite numbers")


def _sq(a, b) -> float:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _nearest(point, centroids) -> int:
    best, best_d = 0, _sq(point, centroids[0])
    for i in range(1, len(centroids)):
        d = _sq(point, centroids[i])
        if d < best_d:
            best, best_d = i, d
    return best


def kmeans(points, k: int, iterations: int = 100, rng=None):
    _check_points(points)
    distinct = list(dict.fromkeys(points))
    if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
        raise ValueError("k must be between 1 and the number of distinct points")
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
        raise ValueError("iterations must be >= 1")
    rng = rng if rng is not None else random.Random(0)
    centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
    labels = [-1] * len(points)
    for _ in range(iterations):
        new_labels = [_nearest(p, centroids) for p in points]
        if new_labels == labels:
            break
        labels = new_labels
        sums = [[0.0, 0.0, 0] for _ in range(k)]
        for p, lab in zip(points, labels):
            sums[lab][0] += p[0]
            sums[lab][1] += p[1]
            sums[lab][2] += 1
        centroids = [(sx / n, sy / n) if n else centroids[i] for i, (sx, sy, n) in enumerate(sums)]
    rounded = [(round(x, 6), round(y, 6)) for x, y in centroids]
    return rounded, labels


def inertia(points, centroids, labels) -> float:
    if len(points) != len(labels):
        raise ValueError("points and labels must have the same length")
    return sum(_sq(p, centroids[lab]) for p, lab in zip(points, labels))
