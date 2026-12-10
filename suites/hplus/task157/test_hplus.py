from src.solution import min_max_normalize


def test_rule02_result_is_placed_in_the_target_range():
    """Rule 2: new_min + [...] * (new_max - new_min)"""
    assert min_max_normalize([2, 4, 6], 10, 20) == [10.0, 15.0, 20.0]
    assert min_max_normalize([0, 5, 10], -1, 1) == [-1.0, 0.0, 1.0]
    assert min_max_normalize([1, 2, 5], 100, 104) == [100.0, 101.0, 104.0]


def test_rule03_smallest_and_largest_value_of_an_unordered_list():
    """Rule 3: where lo = min(values) and hi = max(values)"""
    assert min_max_normalize([30, 10, 20]) == [1.0, 0.0, 0.5]
    assert min_max_normalize([5, -5, 0, 15]) == [0.5, 0.0, 0.25, 1.0]
    assert min_max_normalize([3, 1, 2], 0, 10) == [10.0, 0.0, 5.0]


def test_rule04_values_are_floats_for_int_arguments():
    """Rule 4: Return a new list of floats"""
    constant = min_max_normalize([5, 5, 5], 2, 9)
    assert len(constant) == 3
    assert all(isinstance(v, float) for v in constant)
    single = min_max_normalize([42], 3, 8)
    assert len(single) == 1
    assert isinstance(single[0], float)
    scaled = min_max_normalize([2, 4, 6], 1, 3)
    assert len(scaled) == 3
    assert all(isinstance(v, float) for v in scaled)


def test_rule05_values_are_rounded_to_six_places():
    """Rule 5: each rounded to 6 decimal places using Python's built-in round"""
    assert min_max_normalize([0, 2, 3])[1] == 0.666667
    assert min_max_normalize([1, 2, 4, 8]) == [0.0, 0.142857, 0.428571, 1.0]


def test_rule06_argument_keeps_its_content():
    """Rule 6: the input list is not modified"""
    data = [3, 9, 6]
    min_max_normalize(data, 0, 10)
    assert data == [3, 9, 6]
    same = [4, 4]
    min_max_normalize(same, 1, 2)
    assert same == [4, 4]
