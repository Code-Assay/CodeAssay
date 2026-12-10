import pytest
from src.solution import build_cmd


def test_rule01_str_base_is_one_leading_token():
    """Rule 1: `base` is either a str (the program name) [...] the result starts with those tokens in order"""
    assert build_cmd("grep", {"output": "res.log"})[:2] == ["grep", "--output"]
    assert build_cmd("my-prog", {"verbose": True})[:2] == ["my-prog", "--verbose"]


def test_rule03_verbose_that_is_not_a_bool_raises_value_error():
    """Rule 3: verbose: must be a bool. [...] a value of the wrong type [...] raises ValueError"""
    for bad in ("yes", 0, None):
        with pytest.raises(ValueError):
            build_cmd("prog", {"verbose": bad})


def test_rule05_verbose_false_appends_nothing():
    """Rule 5: if False, append nothing"""
    assert build_cmd(["prog", "-x"], {"verbose": False}) == ["prog", "-x"]
    assert "--verbose" not in build_cmd("prog", {"verbose": False, "timeout": 2})


def test_rule06_timeout_that_is_not_an_int_raises_value_error():
    """Rule 6: timeout: must be a [...] int [...] a value of the wrong type [...] raises ValueError"""
    for bad in (2.5, "30", None):
        with pytest.raises(ValueError):
            build_cmd("prog", {"timeout": bad})


def test_rule07_timeout_zero_or_negative_raises_value_error():
    """Rule 7: strictly positive [...] or out of range, raises ValueError"""
    for bad in (0, -4):
        with pytest.raises(ValueError):
            build_cmd(["prog", "run"], {"timeout": bad})


def test_rule10_output_that_is_not_a_str_raises_value_error():
    """Rule 10: output: must be a str [...] a value of the wrong type [...] raises ValueError"""
    for bad in (["out.txt"], 7, None):
        with pytest.raises(ValueError):
            build_cmd("prog", {"output": bad})


def test_rule12_output_with_newline_raises_value_error():
    """Rule 12: containing no [...] newline"""
    for bad in ("first\nsecond", "report.txt\n"):
        with pytest.raises(ValueError):
            build_cmd("prog", {"output": bad})


def test_rule13_output_with_carriage_return_raises_value_error():
    """Rule 13: containing no [...] or carriage-return characters"""
    for bad in ("first\rsecond", "\rreport.txt"):
        with pytest.raises(ValueError):
            build_cmd("prog", {"output": bad})
