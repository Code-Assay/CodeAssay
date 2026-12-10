import pytest

from src.solution import make_shape


def test_rule02_rectangle_area_is_width_times_height():
    """Rule 2: 'rectangle' (width, height)"""
    assert make_shape("rectangle", width=3, height=7).area() == pytest.approx(21.0)
    assert make_shape("rectangle", width=2.5, height=4.0).area() == pytest.approx(10.0)
    assert make_shape("rectangle", height=2, width=10).area() == pytest.approx(20.0)
