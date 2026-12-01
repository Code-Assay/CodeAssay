import pytest

from src.solution import MissingSecret, load_secrets, redact


def test_worked_example():
    assert load_secrets('APP_TOKEN="abc123"\nOTHER=x\n', ["APP_TOKEN"]) == {"APP_TOKEN": "abc123"}
    assert redact({"APP_TOKEN": "abc123", "APP_PIN": "12"}) == {"APP_TOKEN": "ab***", "APP_PIN": "***"}


def test_comments_blank_lines_and_export_prefix():
    text = "# comment\n\n  export APP_A=1\nAPP_B = two  \n"
    assert load_secrets(text, []) == {"APP_A": "1", "APP_B": "two"}


def test_missing_required_lists_all_sorted():
    with pytest.raises(MissingSecret) as info:
        load_secrets("APP_X=1\n", ["APP_Z", "APP_Y", "APP_X"])
    assert "APP_Y, APP_Z" in str(info.value)
    assert issubclass(MissingSecret, KeyError)


def test_quoted_values_and_escapes():
    text = 'APP_D="a\\nb \\"q\\" #not comment"\nAPP_S=\'raw \\n # kept\'\n'
    result = load_secrets(text, [])
    assert result["APP_D"] == 'a\nb "q" #not comment'
    assert result["APP_S"] == "raw \\n # kept"


def test_unquoted_inline_comment_removed_only_after_space_hash():
    result = load_secrets("APP_URL=http://h/#frag #note\nAPP_HASH=a#b\n", [])
    assert result == {"APP_URL": "http://h/#frag", "APP_HASH": "a#b"}


def test_malformed_lines_raise_value_error_with_line_number():
    for text, line in (("APP_A=1\nnot a pair\n", 2), ("1BAD=x\n", 1), ('APP_Q="open\n', 1), ("APP_R='open\n", 1)):
        with pytest.raises(ValueError) as info:
            load_secrets(text, [])
        assert f"line {line}" in str(info.value)


def test_prefix_filtering_and_custom_prefixes():
    text = "APP_A=1\nDB_B=2\nOTHER=3\n"
    assert load_secrets(text, [], allowed_prefixes=("APP_", "DB_")) == {"APP_A": "1", "DB_B": "2"}
    assert load_secrets(text, [], allowed_prefixes=()) == {}


def test_later_duplicates_override():
    assert load_secrets("APP_A=1\nAP_IGNORED=0\nAPP_A=2\n", ["APP_A"]) == {"APP_A": "2"}


def test_non_str_text_raises_type_error():
    with pytest.raises(TypeError):
        load_secrets(None, [])


def test_redact_edge_cases_and_returns_new_dict():
    original = {"APP_A": "abc", "APP_B": "", "APP_C": "xy"}
    result = redact(original)
    assert result == {"APP_A": "ab***", "APP_B": "***", "APP_C": "***"}
    assert original["APP_A"] == "abc"


def test_empty_value_and_empty_text():
    assert load_secrets("APP_EMPTY=\n", []) == {"APP_EMPTY": ""}
    assert load_secrets("", []) == {}
    with pytest.raises(MissingSecret):
        load_secrets("", ["APP_X"])


def test_keys_are_case_sensitive():
    assert load_secrets("app_lower=1\nAPP_UPPER=2\n", []) == {"APP_UPPER": "2"}


def test_empty_quoted_values_are_allowed():
    text = "APP_A=\"\"\nAPP_B=''\nAPP_C=plain # note\n"
    assert load_secrets(text, ["APP_A", "APP_B", "APP_C"]) == {"APP_A": "", "APP_B": "", "APP_C": "plain"}
