import pytest

from src.solution import TomlError, parse_toml


def test_rule01_toml_error_is_a_value_error():
    """Rule 1: class TomlError(ValueError)"""
    assert issubclass(TomlError, ValueError)
    with pytest.raises(ValueError):
        parse_toml("name = 'a'\nname = 'b'\n")


def test_rule04_hash_inside_a_string_is_not_a_comment():
    """Rule 4: outside a string"""
    assert parse_toml('color = "#ff0000"\n') == {"color": "#ff0000"}
    assert parse_toml("note = 'a # b' # tail\n") == {"note": "a # b"}
    assert parse_toml('tags = ["#one", "two#"] # end\n') == {"tags": ["#one", "two#"]}


def test_rule09_bare_keys_with_digits_hyphen_and_underscore():
    """Rule 9: key is a bare key of letters, digits, '-', and '_'"""
    assert parse_toml("port80 = 1\n") == {"port80": 1}
    assert parse_toml("max-age = 2\n") == {"max-age": 2}
    assert parse_toml("user_name = 3\n") == {"user_name": 3}
    assert parse_toml("2fa = 4\n") == {"2fa": 4}


def test_rule12_four_escapes_of_a_basic_string():
    r"""Rule 12: with the escapes \\, \", \n, and \t"""
    assert parse_toml(r'p = "C:\\dir"') == {"p": "C:\\dir"}
    assert parse_toml(r'q = "say \"hi\" now"') == {"q": 'say "hi" now'}
    assert parse_toml(r'n = "one\ntwo"') == {"n": "one\ntwo"}
    assert parse_toml(r't = "x\ty"') == {"t": "x\ty"}


def test_rule13_other_backslash_sequences_stay_as_two_characters():
    """Rule 13: any other backslash sequence is kept as the two characters"""
    assert parse_toml(r'pattern = "\d+\.\d*"') == {"pattern": r"\d+\.\d*"}
    assert parse_toml(r'share = "50\% off"') == {"share": r"50\% off"}


def test_rule15_backslashes_in_a_literal_string_are_kept():
    """Rule 15: with no escapes"""
    assert parse_toml(r"path = 'C:\temp\new'") == {"path": r"C:\temp\new"}
    assert parse_toml(r"both = 'a\\b'") == {"both": r"a\\b"}


def test_rule17_integer_with_a_sign():
    """Rule 17: with optional sign"""
    assert parse_toml("up = +7\ndown = -12\n") == {"up": 7, "down": -12}


def test_rule18_integer_with_underscores_between_digits():
    """Rule 18: and underscores between digits"""
    assert parse_toml("big = 1_000_000\nsmall = 4_2\n") == {"big": 1000000, "small": 42}


def test_rule20_float_with_an_exponent():
    """Rule 20: or an exponent"""
    result = parse_toml("big = 2e3\nmid = 15e1\n")
    assert result == {"big": 2000.0, "mid": 150.0}
    assert all(isinstance(value, float) for value in result.values())


def test_rule21_true_and_false():
    """Rule 21: true or false"""
    result = parse_toml("on = true\noff = false\nflags = [true, false, true]\n")
    assert result["on"] is True
    assert result["off"] is False
    assert result["flags"] == [True, False, True]


def test_rule29_repeated_table_header_raises():
    """Rule 29: a table header repeated"""
    with pytest.raises(TomlError):
        parse_toml("[db]\nhost = 'a'\n[web]\nport = 1\n[db]\nuser = 'u'\n")
    with pytest.raises(TomlError):
        parse_toml("[a.b]\nx = 1\n[a.b]\ny = 2\n")


def test_rule30_line_without_equals_raises():
    """Rule 30: a line without '='"""
    for text in ("name\n", "a = 1\nplain words here\n", "host 'h'\n"):
        with pytest.raises(TomlError):
            parse_toml(text)


def test_rule31_unterminated_string_raises():
    """Rule 31: an unterminated string"""
    for text in ('title = "never closed\n', "name = 'half\n", 'x = "\n', r'msg = "say \"hi\"'):
        with pytest.raises(TomlError):
            parse_toml(text)


def test_rule33_array_of_mixed_kinds_raises():
    """Rule 33: an array mixing kinds"""
    for text in ('xs = ["a", 1]\n', "xs = [true, 'x']\n", "xs = [1.5, false]\n", "xs = [\n  'a',\n  2,\n]\n"):
        with pytest.raises(TomlError):
            parse_toml(text)


def test_rule34_int_and_float_in_one_array_raise():
    """Rule 34: (int and float count as different kinds)"""
    for text in ("xs = [2.5, 3]\n", "ys = [10, 20, 30.5]\n"):
        with pytest.raises(TomlError):
            parse_toml(text)


def test_rule35_array_without_an_end_raises():
    """Rule 35: and an unterminated array at end of text"""
    for text in ("xs = [1, 2\n", "names = [\n  'a',\n  'b'\n", "k = ["):
        with pytest.raises(TomlError):
            parse_toml(text)
