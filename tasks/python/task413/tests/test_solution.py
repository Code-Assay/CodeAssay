import pytest

from src.solution import grouped_percentiles, percentile


def test_worked_examples():
    assert percentile([1, 2, 3, 4], 50) == 2.5
    assert percentile([1, 2, 3, 4], 25) == 1.75
    rows = [{"g": "a", "v": 1}, {"g": "a", "v": 3}, {"g": "b", "v": 10}]
    assert grouped_percentiles(rows, "g", "v", [0, 50, 100]) == {
        "a": {0: 1.0, 50: 2.0, 100: 3.0},
        "b": {0: 10.0, 50: 10.0, 100: 10.0},
    }


def test_percentile_endpoints_and_unsorted_input():
    values = [7, 1, 4]
    assert percentile(values, 0) == 1.0
    assert percentile(values, 100) == 7.0
    assert percentile(values, 50) == 4.0
    assert values == [7, 1, 4]
    assert isinstance(percentile([2], 50), float)


def test_percentile_interpolation_positions():
    values = [10, 20, 30, 40, 50]
    assert percentile(values, 10) == 14.0
    assert percentile(values, 90) == 46.0
    assert percentile(values, 62.5) == 35.0


def test_percentile_errors():
    with pytest.raises(ValueError):
        percentile([], 50)
    for bad in ([1, "2"], [True], "123", None):
        with pytest.raises(TypeError):
            percentile(bad, 50)
    for p in (-0.1, 100.1, "50", None, True):
        with pytest.raises(ValueError):
            percentile([1, 2], p)


def test_groups_sorted_and_percentile_order_kept():
    rows = [{"g": "z", "v": 1}, {"g": "a", "v": 2}, {"g": "m", "v": 3}]
    result = grouped_percentiles(rows, "g", "v", [100, 0])
    assert list(result) == ["a", "m", "z"]
    assert list(result["a"]) == [100, 0]


def test_group_with_many_values():
    rows = [{"k": "x", "n": n} for n in range(1, 11)] + [{"k": "y", "n": 100}]
    result = grouped_percentiles(rows, "k", "n", [25, 50, 75])
    assert result["x"] == {25: 3.25, 50: 5.5, 75: 7.75}
    assert result["y"] == {25: 100.0, 50: 100.0, 75: 100.0}


def test_missing_keys_raise_key_error():
    with pytest.raises(KeyError):
        grouped_percentiles([{"g": "a"}], "g", "v", [50])
    with pytest.raises(KeyError):
        grouped_percentiles([{"v": 1}], "g", "v", [50])


def test_type_errors_in_rows():
    with pytest.raises(TypeError):
        grouped_percentiles([{"g": 1, "v": 1}], "g", "v", [50])
    with pytest.raises(TypeError):
        grouped_percentiles([{"g": "a", "v": "1"}], "g", "v", [50])
    with pytest.raises(TypeError):
        grouped_percentiles([{"g": "a", "v": True}], "g", "v", [50])
    with pytest.raises(TypeError):
        grouped_percentiles("rows", "g", "v", [50])


def test_empty_inputs_and_bad_percentiles():
    with pytest.raises(ValueError):
        grouped_percentiles([], "g", "v", [50])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", [])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", [101])


def test_float_percentiles_and_float_values():
    rows = [{"g": "a", "v": 0.5}, {"g": "a", "v": 1.5}, {"g": "a", "v": 2.5}]
    result = grouped_percentiles(rows, "g", "v", [12.5, 50.0])
    assert result == {"a": {12.5: 0.75, 50.0: 1.5}}


def test_rows_must_be_a_list_and_percentiles_must_be_numbers():
    with pytest.raises(TypeError):
        grouped_percentiles(({"g": "a", "v": 1},), "g", "v", [50])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", ["50"])


def test_percentile_extremes_do_not_overflow_or_produce_nan():
    assert percentile([-1e308, 1e308], 0) == -1e308
    assert percentile([-1e308, 1e308], 100) == 1e308
    assert percentile([-1e308, 1e308], 50) == 0.0
    assert percentile([float("inf")], 50) == float("inf")
    assert percentile([1, float("inf")], 100) == float("inf")
    with pytest.raises(ValueError):
        percentile([1, float("nan")], 50)
