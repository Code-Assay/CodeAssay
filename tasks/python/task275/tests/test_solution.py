import pytest

from src.solution import TomlError, parse_toml


def test_worked_example():
    assert parse_toml('[server]\nhost = "h"\nports = [80, 443]\n') == {"server": {"host": "h", "ports": [80, 443]}}


def test_scalars_of_every_kind():
    text = 'a = 1\nb = -2_000\nc = 3.5\nd = 1e3\ne = true\nf = false\ng = \'lit\\n\'\n'
    assert parse_toml(text) == {"a": 1, "b": -2000, "c": 3.5, "d": 1000.0, "e": True, "f": False, "g": "lit\\n"}


def test_duplicate_key_raises_with_line_number():
    with pytest.raises(TomlError) as info:
        parse_toml("a = 1\na = 2\n")
    assert "line 2" in str(info.value)


def test_escapes_in_basic_strings_and_comments():
    text = 's = "a\\"b\\\\c\\n\\t#notcomment" # real comment\n'
    assert parse_toml(text) == {"s": 'a"b\\c\n\t#notcomment'}


def test_dotted_keys_and_nested_tables():
    text = "a.b = 1\n[x.y]\nz = 2\n[x]\nw = 3\n"
    assert parse_toml(text) == {"a": {"b": 1}, "x": {"y": {"z": 2}, "w": 3}}


def test_missing_equals_and_unterminated_string():
    with pytest.raises(TomlError) as info:
        parse_toml("just text\n")
    assert "line 1" in str(info.value)
    with pytest.raises(TomlError):
        parse_toml('s = "open\n')
    with pytest.raises(TomlError):
        parse_toml("s = 'open\n")


def test_multiline_array_with_trailing_comma():
    text = "xs = [\n  1,\n  2, # two\n  3,\n]\nafter = 'ok'\n"
    assert parse_toml(text) == {"xs": [1, 2, 3], "after": "ok"}


def test_mixed_array_and_unterminated_array_raise():
    with pytest.raises(TomlError):
        parse_toml("xs = [1, 2.0]\n")
    with pytest.raises(TomlError):
        parse_toml('xs = [1, "a"]\n')
    with pytest.raises(TomlError) as info:
        parse_toml("xs = [1,\n 2\n")
    assert "line 1" in str(info.value)


def test_empty_text_and_only_comments():
    assert parse_toml("") == {}
    assert parse_toml("# c\n\n   # d\n") == {}


def test_repeated_table_header_raises():
    with pytest.raises(TomlError) as info:
        parse_toml("[a]\nx = 1\n[a]\ny = 2\n")
    assert "line 3" in str(info.value)


def test_unrecognized_value_raises():
    for bad in ("v = yes\n", "v = 1.2.3\n", "v = 1__0\n", "v = @\n"):
        with pytest.raises(TomlError):
            parse_toml(bad)


def test_empty_array_and_string_array():
    assert parse_toml("e = []\ns = ['a', \"b\"]\n") == {"e": [], "s": ["a", "b"]}


def test_int_and_float_are_different_kinds_but_plain_ints_stay_int():
    assert parse_toml("v = 10\nw = 10.0\n") == {"v": 10, "w": 10.0}
    assert isinstance(parse_toml("v = 10\n")["v"], int)


def test_empty_strings_and_escape_edge_cases():
    assert parse_toml('a = "" # comment') == {"a": ""}
    assert parse_toml("b = ''") == {"b": ""}
    assert parse_toml('c = "x\\\\"') == {"c": "x\\"}
    assert parse_toml('d = "a\\qb"') == {"d": "a\\qb"}
    with pytest.raises(TomlError):
        parse_toml('e = "a\\"')


def test_blank_lines_do_not_swallow_the_next_line():
    assert parse_toml("a = 1\n\nb = 2\n\n\nc = 3\n") == {"a": 1, "b": 2, "c": 3}


def test_bad_headers_and_keys_raise_toml_error():
    with pytest.raises(TomlError):
        parse_toml("[abc")
    with pytest.raises(TomlError):
        parse_toml("[bad name]")
    with pytest.raises(TomlError):
        parse_toml("bad key = 1")
    with pytest.raises(TomlError):
        parse_toml("justakey")


def test_commas_and_brackets_inside_array_strings():
    assert parse_toml('x = ["a,b", "c]d"]') == {"x": ["a,b", "c]d"]}
    assert parse_toml("y = [\n  'p,q',\n  ']',\n]\n") == {"y": ["p,q", "]"]}
    with pytest.raises(TomlError):
        parse_toml('z = ["a,b]')


def test_escaped_quotes_and_mixed_quotes_inside_array_strings():
    assert parse_toml('x = ["a\\"b]", \'c"d\']') == {"x": ['a"b]', 'c"d']}
    assert parse_toml("y = [\n  \"p\\\\\",\n  'q]',\n]") == {"y": ["p\\", "q]"]}
