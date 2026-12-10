import re

import pytest

from src.solution import load_secrets, redact


def test_rule02_load_secrets_returns_a_dict():
    """Rule 2: load_secrets(text: str, required: list[str], allowed_prefixes: tuple[str, ...] = ('APP_',)) -> dict"""
    assert isinstance(load_secrets("APP_MODE=fast\n", ["APP_MODE"]), dict)
    assert isinstance(load_secrets("", []), dict)


def test_rule04_blank_lines_are_skipped():
    """Rule 4: blank lines [...] are skipped"""
    assert load_secrets("\nAPP_HOST=db1\n\n\nAPP_PORT=5432\n", []) == {"APP_HOST": "db1", "APP_PORT": "5432"}
    assert load_secrets("\n\n\n", []) == {}


def test_rule05_comment_lines_are_skipped():
    """Rule 5: lines whose first non-space character is '#' are skipped"""
    text = "# database settings\nAPP_HOST=db1\n   # indented note\nAPP_PORT=5432\n#APP_OLD=1\n"
    assert load_secrets(text, []) == {"APP_HOST": "db1", "APP_PORT": "5432"}


def test_rule06_leading_export_is_removed():
    """Rule 6: an optional leading 'export ' is removed"""
    assert load_secrets("export APP_REGION=north\nAPP_ZONE=b\n", []) == {"APP_REGION": "north", "APP_ZONE": "b"}
    assert load_secrets("export APP_KEY=k1\nexport APP_SALT=s2\n", ["APP_KEY", "APP_SALT"]) == {"APP_KEY": "k1", "APP_SALT": "s2"}


def test_rule07_line_without_equals_sign_raises_value_error():
    """Rule 7: a line without '=' [...] raises ValueError"""
    for text in ("APP_HOST\n", "APP_A=x\nAPP_B=y\njust some words\n", "APP_TOKEN abc\n"):
        with pytest.raises(ValueError):
            load_secrets(text, [])


def test_rule08_invalid_key_raises_value_error():
    """Rule 8: KEY matches ^[A-Za-z_][A-Za-z0-9_]*$ [...] or with an invalid key raises ValueError"""
    for text in ("9APP=x\n", "APP-NAME=x\n", "APP_A=x\nAPP_SITE.URL=y\n", "=x\n"):
        with pytest.raises(ValueError):
            load_secrets(text, [])


def test_rule09_message_holds_the_one_based_line_number():
    """Rule 9: with the 1-based line number in the message"""
    cases = (
        ("APP_A=x\nAPP_B=y\nAPP_C=z\nno separator here\n", "4"),
        ("APP_A=x\nAPP_B=y\nAPP-C=z\nAPP_D=w\n", "3"),
        ("broken\n", "1"),
    )
    for text, number in cases:
        with pytest.raises(ValueError) as info:
            load_secrets(text, [])
        assert number in re.findall(r"\d+", str(info.value))


def test_rule10_value_is_stripped_of_surrounding_spaces():
    """Rule 10: VALUE is stripped of surrounding spaces"""
    assert load_secrets("APP_CITY=   Tampere\n", []) == {"APP_CITY": "Tampere"}
    assert load_secrets("APP_CITY=  Turku   \nAPP_ZIP= 20100\n", []) == {"APP_CITY": "Turku", "APP_ZIP": "20100"}


def test_rule11_double_quoted_value_without_closing_quote_raises_value_error():
    '''Rule 11: when it starts with a double quote it must end with a matching double quote (ValueError otherwise)'''
    for text in ('APP_NAME="unfinished\n', 'APP_A=x\nAPP_NAME="mixed\'\n', 'APP_NAME="closed" extra\n'):
        with pytest.raises(ValueError):
            load_secrets(text, [])


def test_rule13_backslash_n_in_double_quotes_becomes_a_newline():
    """Rule 13: the two-character sequences backslash n [...] inside it become a newline"""
    assert load_secrets(r'APP_MOTD="first\nsecond"', []) == {"APP_MOTD": "first\nsecond"}
    assert load_secrets(r'APP_CERT="-----BEGIN\nabc\n-----END"', []) == {"APP_CERT": "-----BEGIN\nabc\n-----END"}


def test_rule14_backslash_doublequote_becomes_a_double_quote():
    """Rule 14: backslash-doublequote inside it become [...] a double quote"""
    assert load_secrets(r'APP_GREETING="say \"hello\" twice"', []) == {"APP_GREETING": 'say "hello" twice'}
    assert load_secrets(r'APP_JSON="{\"a\": 1}"', []) == {"APP_JSON": '{"a": 1}'}


def test_rule16_single_quoted_content_is_kept_literally():
    """Rule 16: its content is kept literally"""
    text = "\n".join([r"APP_PATTERN='a\nb'", r"""APP_SAY='he said \"hi\"'""", "APP_NOTE='x #y'"])
    assert load_secrets(text, []) == {"APP_PATTERN": r"a\nb", "APP_SAY": r'he said \"hi\"', "APP_NOTE": "x #y"}


def test_rule19_later_duplicate_overrides_the_earlier_one():
    """Rule 19: later duplicates overriding earlier ones"""
    assert load_secrets("APP_LEVEL=debug\nAPP_LEVEL=info\nAPP_LEVEL=warn\n", []) == {"APP_LEVEL": "warn"}
    assert load_secrets("APP_X=old\nAPP_Y=keep\nAPP_X=new\n", ["APP_X"]) == {"APP_X": "new", "APP_Y": "keep"}


def test_rule25_redact_returns_a_new_dict():
    """Rule 25: redact returns a new dict"""
    config = {"APP_USER": "marianne", "APP_CODE": "7"}
    result = redact(config)
    assert isinstance(result, dict)
    assert result is not config
