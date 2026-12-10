import pytest
from src.solution import assert_almost_equal


def test_rule03_message_holds_not_almost_equal():
    """Rule 3: with a message containing 'not almost equal'"""
    with pytest.raises(AssertionError) as excinfo:
        assert_almost_equal(3.0, 4.5)
    assert "not almost equal" in str(excinfo.value)
    with pytest.raises(AssertionError) as excinfo:
        assert_almost_equal(10.0, 10.5, places=3)
    assert "not almost equal" in str(excinfo.value)
