from src.solution import find_outliers


def test_rule03_z_score_equal_to_the_threshold_is_not_returned():
    """Rule 3: strictly greater than z_threshold"""
    # mean 1, population standard deviation 2, so the z-score of 5 is 2 without rounding
    assert find_outliers([0, 0, 0, 0, 5], 2) == []
    # mean 0, population standard deviation 1, z-scores -1 and 1
    assert find_outliers([-1, 1], 1) == []
    # mean 15, population standard deviation 5, z-scores -1 and 1
    assert find_outliers([10, 20, 10, 20], 1) == []


def test_rule04_outliers_keep_the_order_of_the_input():
    """Rule 4: in their original order"""
    data = [9, 0, 0, 0, 0, 0, 0, 0, -9, 0, 0, 0, 0, 0, 0, 0, 7]
    assert find_outliers(data, 1.5) == [9, -9, 7]
    data = [60, 0, 0, 0, 0, 0, 0, -60, 0, 0, 0, 0, 0, 0, 45]
    assert find_outliers(data, 1.5) == [60, -60, 45]


def test_rule05_population_standard_deviation():
    """Rule 5: The z-score uses the population standard deviation (variance = mean of squared deviations, dividing by N)"""
    # z-score of 20: 1.73 when the variance divides by N, 1.5 when it divides by N - 1
    assert find_outliers([10, 10, 10, 20], 1.6) == [20]
    # z-score of 9: 1.41 with N, 1.15 with N - 1
    assert find_outliers([1, 1, 9], 1.3) == [9]
    # z-score of -4: -3.0 with N, -2.85 with N - 1
    assert find_outliers([6, 6, 6, 6, 6, 6, 6, 6, 6, -4], 2.9) == [-4]


def test_rule07_equal_values_return_an_empty_list():
    """Rule 7: Returns [] when the standard deviation is 0"""
    assert find_outliers([7, 7, 7], 1.0) == []
    assert find_outliers([2.5, 2.5], 3) == []


def test_rule08_worked_example():
    """Rule 8: Example: find_outliers([2, 2, 2, 2, 100], 1.5) -> [100]"""
    assert find_outliers([2, 2, 2, 2, 100], 1.5) == [100]
