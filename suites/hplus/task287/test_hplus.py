import math
import random

import pytest

from src.solution import kmeans


def test_rule02_initial_centroids_are_sampled_from_the_unique_points():
    """Rule 2: where distinct_points is the list of unique points"""
    # k equals the number of unique points, so every unique point stays a centroid
    # and the returned centroids are the sampled points in the sampled order
    points = [(0, 9), (0, 9), (3, 1), (0, 9), (7, 2), (3, 1)]
    unique = [(0, 9), (3, 1), (7, 2)]
    for seed in (1, 2, 5):
        start = random.Random(seed).sample(unique, 3)
        centroids, labels = kmeans(points, 3, rng=random.Random(seed))
        assert [tuple(c) for c in centroids] == start
        assert labels == [start.index(p) for p in points]


def test_rule03_unique_points_are_listed_in_first_appearance_order():
    """Rule 3: in first-appearance order"""
    # k equals the number of unique points, so the returned centroids are the sampled points
    for points in ([(8, 3), (1, 6), (4, 0), (2, 2)], [(5, 5), (9, 1), (5, 5), (0, 4)]):
        unique = list(dict.fromkeys(points))
        for seed in (3, 4):
            start = random.Random(seed).sample(unique, len(unique))
            centroids, labels = kmeans(points, len(unique), rng=random.Random(seed))
            assert [tuple(c) for c in centroids] == start
            assert labels == [start.index(p) for p in points]


def test_rule09_loop_stops_after_the_given_number_of_rounds():
    """Rule 9: the loop stops after iterations rounds"""

    class Fixed(random.Random):
        def sample(self, population, k, **kwargs):
            return [(0, 0), (2, 0)]

    points = [(0, 0), (2, 0), (6, 0), (12, 0), (20, 0)]
    # round 1 gives the clusters {0} and {2, 6, 12, 20}, round 2 gives {0, 2} and {6, 12, 20},
    # and the labels still change in round 3
    centroids, _ = kmeans(points, 2, iterations=1, rng=Fixed(0))
    assert [tuple(c) for c in centroids] == [(0.0, 0.0), (10.0, 0.0)]
    centroids, _ = kmeans(points, 2, iterations=2, rng=Fixed(0))
    assert [tuple(c) for c in centroids] == [(1.0, 0.0), (12.666667, 0.0)]


def test_rule16_iterations_below_one_raises_value_error():
    """Rule 16: iterations < 1"""
    points = [(1, 2), (3, 4), (8, 9)]
    for iterations in (0, -1, -50):
        with pytest.raises(ValueError):
            kmeans(points, 2, iterations=iterations)


def test_rule17_point_that_is_not_a_pair_raises_value_error():
    """Rule 17: or a point that is not a pair"""
    for bad in ((1, 2, 3), (), 7):
        with pytest.raises(ValueError):
            kmeans([(0, 0), bad, (4, 4)], 2)


def test_rule18_coordinate_that_is_not_a_number_raises_value_error():
    """Rule 18: of finite numbers"""
    for bad in ((None, 2), (5, "x"), ("north", "south")):
        with pytest.raises(ValueError):
            kmeans([(0, 0), (4, 4), bad], 2)


def test_rule19_nan_or_infinite_coordinate_raises_value_error():
    """Rule 19: (NaN or infinity raises ValueError)"""
    for bad in ((2.0, math.nan), (2.0, math.inf), (-math.inf, 2.0)):
        with pytest.raises(ValueError):
            kmeans([bad, (1, 1), (5, 5)], 2)
