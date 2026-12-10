import pytest
from src.solution import z_scores


def test_rule04_fewer_than_two_elements_raise_value_error():
    """Rule 4: Raises ValueError if len(data)<2"""
    with pytest.raises(ValueError):
        z_scores([])
    with pytest.raises(ValueError):
        z_scores([-3.5])


def test_rule06_worked_example():
    """Rule 6: Example: z_scores([2,4,4,4,5,5,7,9]) -> [-1.5,-0.5,-0.5,-0.5,0.0,0.0,1.0,2.0]"""
    result = z_scores([2, 4, 4, 4, 5, 5, 7, 9])
    assert result == pytest.approx([-1.5, -0.5, -0.5, -0.5, 0.0, 0.0, 1.0, 2.0], abs=1e-9)
