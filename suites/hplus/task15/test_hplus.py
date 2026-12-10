import pytest
from src.solution import safe_eval


def test_rule01_literals_with_a_decimal_point():
    """Rule 1: evaluates an arithmetic expression that contains only numeric literals"""
    assert safe_eval("2.5") == 2.5
    assert safe_eval("1.5 + 2.25") == 3.75
    assert safe_eval("0.5 * 8") == 4.0


def test_rule05_result_of_integer_expression_is_a_float():
    """Rule 5: returns the result as a float"""
    for expr in ("6", "4 - 1", "2 ** 5"):
        assert isinstance(safe_eval(expr), float)


def test_rule06_name_raises_value_error():
    """Rule 6: Any other syntax -- names [...] -- raises ValueError"""
    with pytest.raises(ValueError):
        safe_eval("y")
    with pytest.raises(ValueError):
        safe_eval("2 * pi")


def test_rule09_subscript_raises_value_error():
    """Rule 9: subscripts [...] raises ValueError"""
    with pytest.raises(ValueError):
        safe_eval("[4, 5][0]")
    with pytest.raises(ValueError):
        safe_eval("(7, 8)[1]")


def test_rule11_lambda_raises_value_error():
    """Rule 11: lambdas [...] raises ValueError"""
    with pytest.raises(ValueError):
        safe_eval("lambda: 1")
    with pytest.raises(ValueError):
        safe_eval("lambda x: x + 1")


def test_rule14_exponent_above_1000_raises_value_error():
    """Rule 14: a power operation whose exponent has [...] greater than 1000 raises ValueError"""
    with pytest.raises(ValueError):
        safe_eval("2 ** 1001")
    with pytest.raises(ValueError):
        safe_eval("1 ** 5000")
    # an exponent of 1000 is not greater than 1000
    assert safe_eval("1 ** 1000") == 1.0


def test_rule15_negative_exponent_below_minus_1000_raises_value_error():
    """Rule 15: magnitude"""
    with pytest.raises(ValueError):
        safe_eval("2 ** -1001")
    with pytest.raises(ValueError):
        safe_eval("10 ** -2000")
