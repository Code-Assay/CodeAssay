import pytest

from src.solution import TomlError, parse_toml


def test_worked_example():
    assert parse_toml('[server]\nhost = "h"\nports = [80, 443]\n') == {"server": {"host": "h", "ports": [80, 443]}}


def test_duplicate_key_raises_with_line_number():
    with pytest.raises(TomlError) as info:
        parse_toml("a = 1\na = 2\n")
    assert "line 2" in str(info.value)


def test_dotted_keys_and_nested_tables():
    text = "a.b = 1\n[x.y]\nz = 2\n[x]\nw = 3\n"
    assert parse_toml(text) == {"a": {"b": 1}, "x": {"y": {"z": 2}, "w": 3}}


def test_multiline_array_with_trailing_comma():
    text = "xs = [\n  1,\n  2, # two\n  3,\n]\nafter = 'ok'\n"
    assert parse_toml(text) == {"xs": [1, 2, 3], "after": "ok"}


def test_empty_text_and_only_comments():
    assert parse_toml("") == {}
    assert parse_toml("# c\n\n   # d\n") == {}


def test_unrecognized_value_raises():
    for bad in ("v = yes\n", "v = 1.2.3\n", "v = 1__0\n", "v = @\n"):
        with pytest.raises(TomlError):
            parse_toml(bad)


def test_int_and_float_are_different_kinds_but_plain_ints_stay_int():
    assert parse_toml("v = 10\nw = 10.0\n") == {"v": 10, "w": 10.0}
    assert isinstance(parse_toml("v = 10\n")["v"], int)


def test_blank_lines_do_not_swallow_the_next_line():
    assert parse_toml("a = 1\n\nb = 2\n\n\nc = 3\n") == {"a": 1, "b": 2, "c": 3}


def test_commas_and_brackets_inside_array_strings():
    assert parse_toml('x = ["a,b", "c]d"]') == {"x": ["a,b", "c]d"]}
    assert parse_toml("y = [\n  'p,q',\n  ']',\n]\n") == {"y": ["p,q", "]"]}
    with pytest.raises(TomlError):
        parse_toml('z = ["a,b]')
