import pytest

from src.solution import render_template


def test_rule04_digits_are_allowed_in_a_name():
    """Rule 4: name is one or more ASCII letters, digits"""
    assert render_template("{v2} and {007}", {"v2": "x", "007": "bond"}) == "x and bond"


def test_rule05_underscores_are_allowed_in_a_name():
    """Rule 5: name is one or more [...] or underscores"""
    assert render_template("{first_name} {_}", {"first_name": "Al", "_": "!"}) == "Al !"


def test_rule09_doubled_braces_around_a_name_are_literal():
    """Rule 9: Scanning is strictly left-to-right"""
    assert render_template("{{a}}", {"a": "V"}) == "{a}"
    assert render_template("{{item}} is {item}", {"item": 7}) == "{item} is 7"


def test_rule10_names_are_case_sensitive():
    """Rule 10: case-sensitive"""
    assert render_template("{id}/{ID}", {"id": "low", "ID": "up"}) == "low/up"
    with pytest.raises(KeyError):
        render_template("{Total}", {"total": 3})


def test_rule14_empty_placeholder_raises_value_error():
    """Rule 14: Raise ValueError if a '{' is not part of '{{' nor a valid '{name}' (this includes empty '{}'"""
    with pytest.raises(ValueError):
        render_template("start {} end", {"a": 1})
    with pytest.raises(ValueError):
        render_template("{a}{}", {"a": 1, "": "x"})


def test_rule15_name_with_illegal_character_raises_value_error():
    """Rule 15: a name with an illegal character"""
    with pytest.raises(ValueError):
        render_template("{first-name}", {"first-name": "Al"})
    with pytest.raises(ValueError):
        render_template("total {a.b}", {"a": 1, "a.b": 2})


def test_rule17_lone_closing_brace_raises_value_error():
    """Rule 17: or if a '}' is not part of '}}' and does not close a placeholder"""
    with pytest.raises(ValueError):
        render_template("tail}", {})
    with pytest.raises(ValueError):
        render_template("} head {x}", {"x": 1})


def test_rule18_empty_template_returns_empty_string():
    """Rule 18: An empty template returns ''"""
    assert render_template("", {}) == ""
    assert render_template("", {"name": "Al"}) == ""
