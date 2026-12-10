from src.solution import reverse_words


def test_rule04_run_of_spaces_between_words_is_collapsed():
    """Rule 4: and is collapsed"""
    assert reverse_words("alpha    beta") == "beta alpha"
    assert reverse_words("one  two   three") == "three two one"


def test_rule05_leading_and_trailing_spaces_are_ignored():
    """Rule 5: and leading/trailing whitespace is ignored"""
    assert reverse_words("   red green  ") == "green red"


def test_rule06_empty_string_returns_empty_string():
    """Rule 6: A string that is empty [...] returns \"\""""
    assert reverse_words("") == ""


def test_rule08_worked_example():
    """Rule 8: Example: reverse_words("  hello   world ") -> "world hello\""""
    assert reverse_words("  hello   world ") == "world hello"
