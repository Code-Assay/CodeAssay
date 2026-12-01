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
