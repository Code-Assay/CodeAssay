# task365: Secure Configuration Loader

## Description

Implement class MissingSecret(KeyError), load_secrets(text: str, required: list[str], allowed_prefixes: tuple[str, ...] = ('APP_',)) -> dict, and redact(config: dict) -> dict. load_secrets parses dotenv-style text line by line: blank lines and lines whose first non-space character is '#' are skipped; an optional leading 'export ' is removed; the line must then be KEY=VALUE where KEY matches ^[A-Za-z_][A-Za-z0-9_]*$ (a line without '=' or with an invalid key raises ValueError with the 1-based line number in the message); VALUE is stripped of surrounding spaces, and when it starts with a double quote it must end with a matching double quote (ValueError otherwise), the quotes are removed, and the two-character sequences backslash n and backslash-doublequote inside it become a newline and a double quote; when it starts with a single quote it must end with one and its content is kept literally; an unquoted value has a trailing ' #comment' removed (a space followed by a hash and anything after it). Only keys that start with one of allowed_prefixes are kept, later duplicates overriding earlier ones. After parsing, every name in required that is absent from the result makes load_secrets raise MissingSecret whose message lists all the missing names sorted and comma-separated. Non-str text raises TypeError. redact returns a new dict with every value replaced by its first two characters followed by '***', or just '***' when the value has fewer than three characters. Example: load_secrets('APP_TOKEN="abc123"\nOTHER=x\n', ['APP_TOKEN']) == {'APP_TOKEN': 'abc123'} and redact({'APP_TOKEN': 'abc123', 'APP_PIN': '12'}) == {'APP_TOKEN': 'ab***', 'APP_PIN': '***'}.

## Reference solution (src/solution.py)

```python
import re

_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class MissingSecret(KeyError):
    """One or more required keys are absent."""


def _parse_value(raw: str, line_no: int) -> str:
    raw = raw.strip()
    if raw.startswith('"'):
        if len(raw) < 2 or not raw.endswith('"'):
            raise ValueError(f"line {line_no}: unterminated double quote")
        return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
    if raw.startswith("'"):
        if len(raw) < 2 or not raw.endswith("'"):
            raise ValueError(f"line {line_no}: unterminated single quote")
        return raw[1:-1]
    return raw.split(" #", 1)[0].rstrip()


def load_secrets(text: str, required: list, allowed_prefixes: tuple = ("APP_",)) -> dict:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    config: dict = {}
    for line_no, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("export "):
            stripped = stripped[len("export "):].lstrip()
        key, sep, raw = stripped.partition("=")
        key = key.strip()
        if not sep or not _KEY.match(key):
            raise ValueError(f"line {line_no}: expected KEY=VALUE")
        value = _parse_value(raw, line_no)
        if any(key.startswith(prefix) for prefix in allowed_prefixes):
            config[key] = value
    missing = sorted(name for name in required if name not in config)
    if missing:
        raise MissingSecret(", ".join(missing))
    return config


def redact(config: dict) -> dict:
    return {key: (value[:2] + "***" if len(value) >= 3 else "***") for key, value in config.items()}
```

## Full test suite (tests/test_solution.py)

```python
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
```
