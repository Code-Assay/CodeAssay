import pytest

from src.solution import MissingSecret, load_secrets, redact


def test_worked_example():
    assert load_secrets('APP_TOKEN="abc123"\nOTHER=x\n', ["APP_TOKEN"]) == {"APP_TOKEN": "abc123"}
    assert redact({"APP_TOKEN": "abc123", "APP_PIN": "12"}) == {"APP_TOKEN": "ab***", "APP_PIN": "***"}


def test_missing_required_lists_all_sorted():
    with pytest.raises(MissingSecret) as info:
        load_secrets("APP_X=1\n", ["APP_Z", "APP_Y", "APP_X"])
    assert "APP_Y, APP_Z" in str(info.value)
    assert issubclass(MissingSecret, KeyError)


def test_unquoted_inline_comment_removed_only_after_space_hash():
    result = load_secrets("APP_URL=http://h/#frag #note\nAPP_HASH=a#b\n", [])
    assert result == {"APP_URL": "http://h/#frag", "APP_HASH": "a#b"}


def test_prefix_filtering_and_custom_prefixes():
    text = "APP_A=1\nDB_B=2\nOTHER=3\n"
    assert load_secrets(text, [], allowed_prefixes=("APP_", "DB_")) == {"APP_A": "1", "DB_B": "2"}
    assert load_secrets(text, [], allowed_prefixes=()) == {}


def test_non_str_text_raises_type_error():
    with pytest.raises(TypeError):
        load_secrets(None, [])


def test_empty_value_and_empty_text():
    assert load_secrets("APP_EMPTY=\n", []) == {"APP_EMPTY": ""}
    assert load_secrets("", []) == {}
    with pytest.raises(MissingSecret):
        load_secrets("", ["APP_X"])


def test_empty_quoted_values_are_allowed():
    text = "APP_A=\"\"\nAPP_B=''\nAPP_C=plain # note\n"
    assert load_secrets(text, ["APP_A", "APP_B", "APP_C"]) == {"APP_A": "", "APP_B": "", "APP_C": "plain"}
