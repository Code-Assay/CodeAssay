import math
import random

import pytest

from src.solution import inertia, kmeans

TWO_GROUPS = [(0, 0), (0, 1), (1, 0), (10, 10), (10, 11), (11, 10)]


def test_k_equals_one_gives_the_mean():
    centroids, labels = kmeans([(0, 0), (2, 0), (4, 6)], 1)
    assert centroids == [(2.0, 2.0)]
    assert labels == [0, 0, 0]


def test_k_equals_number_of_distinct_points_with_duplicates():
    points = [(0, 0), (0, 0), (5, 5)]
    centroids, labels = kmeans(points, 2)
    assert sorted(centroids) == [(0.0, 0.0), (5.0, 5.0)]
    assert labels[0] == labels[1] != labels[2]


def test_malformed_point_raises_value_error():
    with pytest.raises(ValueError):
        kmeans([(0, 0), (1,)], 1)
    with pytest.raises(ValueError):
        kmeans([(0, 0), (1, "a")], 1)
    with pytest.raises(ValueError):
        kmeans([(0, 0), (True, 1)], 1)


def test_iterations_must_be_positive_int():
    with pytest.raises(ValueError):
        kmeans(TWO_GROUPS, 2, iterations=0)
    with pytest.raises(ValueError):
        kmeans(TWO_GROUPS, 2, iterations=True)


def test_inertia_of_perfect_centroids_is_zero():
    points = [(1, 1), (1, 1), (4, 4)]
    assert inertia(points, [(1.0, 1.0), (4.0, 4.0)], [0, 0, 1]) == 0.0


def test_converges_before_iteration_limit_on_separated_data():
    centroids, labels = kmeans(TWO_GROUPS, 2, iterations=1000)
    assert sorted(centroids) == [(0.333333, 0.333333), (10.333333, 10.333333)]


def test_non_finite_coordinates_raise_value_error():
    for bad in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError):
            kmeans([(0, 0), (bad, 1)], 1)


def test_empty_cluster_arises_from_valid_data_and_keeps_its_centroid():
    points = [(2, 2), (5, 4), (6, 6), (1, 4), (3, 1)]
    centroids, labels = kmeans(points, 3, rng=random.Random(0))
    assert labels == [2, 0, 0, 2, 2]
    assert 1 not in labels
    assert centroids[1] == (4.0, 2.5)
