import pytest

from src.solution import MissingSecret, load_secrets, redact


def test_comments_blank_lines_and_export_prefix():
    text = "# comment\n\n  export APP_A=1\nAPP_B = two  \n"
    assert load_secrets(text, []) == {"APP_A": "1", "APP_B": "two"}


def test_quoted_values_and_escapes():
    text = 'APP_D="a\\nb \\"q\\" #not comment"\nAPP_S=\'raw \\n # kept\'\n'
    result = load_secrets(text, [])
    assert result["APP_D"] == 'a\nb "q" #not comment'
    assert result["APP_S"] == "raw \\n # kept"


def test_malformed_lines_raise_value_error_with_line_number():
    for text, line in (("APP_A=1\nnot a pair\n", 2), ("1BAD=x\n", 1), ('APP_Q="open\n', 1), ("APP_R='open\n", 1)):
        with pytest.raises(ValueError) as info:
            load_secrets(text, [])
        assert f"line {line}" in str(info.value)


def test_later_duplicates_override():
    assert load_secrets("APP_A=1\nAP_IGNORED=0\nAPP_A=2\n", ["APP_A"]) == {"APP_A": "2"}


def test_redact_edge_cases_and_returns_new_dict():
    original = {"APP_A": "abc", "APP_B": "", "APP_C": "xy"}
    result = redact(original)
    assert result == {"APP_A": "ab***", "APP_B": "***", "APP_C": "***"}
    assert original["APP_A"] == "abc"


def test_keys_are_case_sensitive():
    assert load_secrets("app_lower=1\nAPP_UPPER=2\n", []) == {"APP_UPPER": "2"}
