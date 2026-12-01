import pytest

from src.solution import TomlError, parse_toml


def test_scalars_of_every_kind():
    text = 'a = 1\nb = -2_000\nc = 3.5\nd = 1e3\ne = true\nf = false\ng = \'lit\\n\'\n'
    assert parse_toml(text) == {"a": 1, "b": -2000, "c": 3.5, "d": 1000.0, "e": True, "f": False, "g": "lit\\n"}


def test_escapes_in_basic_strings_and_comments():
    text = 's = "a\\"b\\\\c\\n\\t#notcomment" # real comment\n'
    assert parse_toml(text) == {"s": 'a"b\\c\n\t#notcomment'}


def test_missing_equals_and_unterminated_string():
    with pytest.raises(TomlError) as info:
        parse_toml("just text\n")
    assert "line 1" in str(info.value)
    with pytest.raises(TomlError):
        parse_toml('s = "open\n')
    with pytest.raises(TomlError):
        parse_toml("s = 'open\n")


def test_mixed_array_and_unterminated_array_raise():
    with pytest.raises(TomlError):
        parse_toml("xs = [1, 2.0]\n")
    with pytest.raises(TomlError):
        parse_toml('xs = [1, "a"]\n')
    with pytest.raises(TomlError) as info:
        parse_toml("xs = [1,\n 2\n")
    assert "line 1" in str(info.value)


def test_repeated_table_header_raises():
    with pytest.raises(TomlError) as info:
        parse_toml("[a]\nx = 1\n[a]\ny = 2\n")
    assert "line 3" in str(info.value)


def test_empty_array_and_string_array():
    assert parse_toml("e = []\ns = ['a', \"b\"]\n") == {"e": [], "s": ["a", "b"]}


def test_empty_strings_and_escape_edge_cases():
    assert parse_toml('a = "" # comment') == {"a": ""}
    assert parse_toml("b = ''") == {"b": ""}
    assert parse_toml('c = "x\\\\"') == {"c": "x\\"}
    assert parse_toml('d = "a\\qb"') == {"d": "a\\qb"}
    with pytest.raises(TomlError):
        parse_toml('e = "a\\"')


def test_bad_headers_and_keys_raise_toml_error():
    with pytest.raises(TomlError):
        parse_toml("[abc")
    with pytest.raises(TomlError):
        parse_toml("[bad name]")
    with pytest.raises(TomlError):
        parse_toml("bad key = 1")
    with pytest.raises(TomlError):
        parse_toml("justakey")


def test_escaped_quotes_and_mixed_quotes_inside_array_strings():
    assert parse_toml('x = ["a\\"b]", \'c"d\']') == {"x": ['a"b]', 'c"d']}
    assert parse_toml("y = [\n  \"p\\\\\",\n  'q]',\n]") == {"y": ["p\\", "q]"]}
