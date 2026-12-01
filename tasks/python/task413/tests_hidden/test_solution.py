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


def test_percentile_interpolation_positions():
    values = [10, 20, 30, 40, 50]
    assert percentile(values, 10) == 14.0
    assert percentile(values, 90) == 46.0
    assert percentile(values, 62.5) == 35.0


def test_groups_sorted_and_percentile_order_kept():
    rows = [{"g": "z", "v": 1}, {"g": "a", "v": 2}, {"g": "m", "v": 3}]
    result = grouped_percentiles(rows, "g", "v", [100, 0])
    assert list(result) == ["a", "m", "z"]
    assert list(result["a"]) == [100, 0]


def test_missing_keys_raise_key_error():
    with pytest.raises(KeyError):
        grouped_percentiles([{"g": "a"}], "g", "v", [50])
    with pytest.raises(KeyError):
        grouped_percentiles([{"v": 1}], "g", "v", [50])


def test_empty_inputs_and_bad_percentiles():
    with pytest.raises(ValueError):
        grouped_percentiles([], "g", "v", [50])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", [])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", [101])


def test_rows_must_be_a_list_and_percentiles_must_be_numbers():
    with pytest.raises(TypeError):
        grouped_percentiles(({"g": "a", "v": 1},), "g", "v", [50])
    with pytest.raises(ValueError):
        grouped_percentiles([{"g": "a", "v": 1}], "g", "v", ["50"])
