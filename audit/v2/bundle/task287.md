# task287: K-Means in the Plane

## Description

Implement kmeans(points: list[tuple[float, float]], k: int, iterations: int = 100, rng: random.Random | None = None) -> tuple[list[tuple[float, float]], list[int]] and inertia(points, centroids, labels) -> float. kmeans runs Lloyd's algorithm on 2-D points: the initial centroids are k distinct points chosen with rng.sample(distinct_points, k) where distinct_points is the list of unique points in first-appearance order and rng defaults to random.Random(0); each iteration assigns every point to the centroid with the smallest squared Euclidean distance, ties going to the lower centroid index, then moves each centroid to the mean of its points, keeping the previous centroid when a cluster is empty; the loop stops after iterations rounds or as soon as an assignment round changes no label. The returned centroids are rounded to 6 decimals and the labels list gives each point's centroid index in input order. inertia returns the sum over points of the squared distance to their labeled centroid. Errors raise ValueError: an empty points list, k < 1, k greater than the number of distinct points, iterations < 1, or a point that is not a pair of finite numbers (NaN or infinity raises ValueError). inertia raises ValueError when points and labels differ in length and IndexError when a label is not a valid centroid index. Example: with points (0, 0), (0, 1), (1, 0), (10, 10), (10, 11), (11, 10) and k=2, kmeans returns centroids at (0.333333, 0.333333) and (10.333333, 10.333333) in some order, labels that put the first three points together and the last three together, and inertia about 2.666667.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import math
import random

import pytest

from src.solution import inertia, kmeans

TWO_GROUPS = [(0, 0), (0, 1), (1, 0), (10, 10), (10, 11), (11, 10)]


def test_worked_example_two_groups():
    centroids, labels = kmeans(TWO_GROUPS, 2)
    assert sorted(centroids) == [(0.333333, 0.333333), (10.333333, 10.333333)]
    assert labels[0] == labels[1] == labels[2]
    assert labels[3] == labels[4] == labels[5]
    assert labels[0] != labels[3]
    assert inertia(TWO_GROUPS, centroids, labels) == pytest.approx(2.666667, abs=1e-5)


def test_k_equals_one_gives_the_mean():
    centroids, labels = kmeans([(0, 0), (2, 0), (4, 6)], 1)
    assert centroids == [(2.0, 2.0)]
    assert labels == [0, 0, 0]


def test_empty_points_and_bad_k_raise_value_error():
    with pytest.raises(ValueError):
        kmeans([], 1)
    with pytest.raises(ValueError):
        kmeans([(0, 0), (1, 1)], 0)
    with pytest.raises(ValueError):
        kmeans([(0, 0), (1, 1)], 3)


def test_k_equals_number_of_distinct_points_with_duplicates():
    points = [(0, 0), (0, 0), (5, 5)]
    centroids, labels = kmeans(points, 2)
    assert sorted(centroids) == [(0.0, 0.0), (5.0, 5.0)]
    assert labels[0] == labels[1] != labels[2]


def test_same_rng_seed_is_reproducible_and_default_is_seed_zero():
    pts = [(random.Random(3).random(), i) for i in range(20)]
    a = kmeans(pts, 3, rng=random.Random(0))
    b = kmeans(pts, 3, rng=random.Random(0))
    c = kmeans(pts, 3)
    assert a == b == c


def test_malformed_point_raises_value_error():
    with pytest.raises(ValueError):
        kmeans([(0, 0), (1,)], 1)
    with pytest.raises(ValueError):
        kmeans([(0, 0), (1, "a")], 1)
    with pytest.raises(ValueError):
        kmeans([(0, 0), (True, 1)], 1)


def test_ties_go_to_the_lower_centroid_index():
    # centroids start as the two sampled points; the point (1, 0) is equidistant
    class Fixed:
        def sample(self, population, k):
            return [(0, 0), (2, 0)]

    centroids, labels = kmeans([(0, 0), (2, 0), (1, 0)], 2, iterations=1, rng=Fixed())
    assert labels[2] == 0
    assert centroids == [(0.5, 0.0), (2.0, 0.0)]


def test_iterations_must_be_positive_int():
    with pytest.raises(ValueError):
        kmeans(TWO_GROUPS, 2, iterations=0)
    with pytest.raises(ValueError):
        kmeans(TWO_GROUPS, 2, iterations=True)


def test_single_iteration_moves_centroids_once():
    class Fixed:
        def sample(self, population, k):
            return [(0, 0), (10, 10)]

    centroids, labels = kmeans(TWO_GROUPS, 2, iterations=1, rng=Fixed())
    assert centroids == [(0.333333, 0.333333), (10.333333, 10.333333)]
    assert labels == [0, 0, 0, 1, 1, 1]


def test_inertia_of_perfect_centroids_is_zero():
    points = [(1, 1), (1, 1), (4, 4)]
    assert inertia(points, [(1.0, 1.0), (4.0, 4.0)], [0, 0, 1]) == 0.0


def test_empty_cluster_keeps_previous_centroid():
    class Fixed:
        def sample(self, population, k):
            return [(0, 0), (100, 100)]

    centroids, labels = kmeans([(0, 0), (1, 1), (2, 2)], 2, rng=Fixed())
    assert centroids[1] == (100.0, 100.0)
    assert labels == [0, 0, 0]


def test_converges_before_iteration_limit_on_separated_data():
    centroids, labels = kmeans(TWO_GROUPS, 2, iterations=1000)
    assert sorted(centroids) == [(0.333333, 0.333333), (10.333333, 10.333333)]


def test_points_must_be_a_list_and_k_must_not_be_bool():
    with pytest.raises(ValueError):
        kmeans(((0, 0), (1, 1)), 1)
    with pytest.raises(ValueError):
        kmeans([(0, 0), (1, 1)], True)


def test_non_finite_coordinates_raise_value_error():
    for bad in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError):
            kmeans([(0, 0), (bad, 1)], 1)


def test_inertia_rejects_mismatched_lengths_and_bad_labels():
    with pytest.raises(ValueError):
        inertia([(0, 0), (1, 1)], [(0.0, 0.0)], [0])
    with pytest.raises(IndexError):
        inertia([(0, 0)], [(0.0, 0.0)], [1])


def test_empty_cluster_arises_from_valid_data_and_keeps_its_centroid():
    points = [(2, 2), (5, 4), (6, 6), (1, 4), (3, 1)]
    centroids, labels = kmeans(points, 3, rng=random.Random(0))
    assert labels == [2, 0, 0, 2, 2]
    assert 1 not in labels
    assert centroids[1] == (4.0, 2.5)
```
