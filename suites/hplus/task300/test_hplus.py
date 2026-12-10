import pytest

from src.solution import split_words


def test_rule02_nothing_is_expanded():
    """Rule 2: without any expansion"""
    assert split_words("echo $HOME ${USER}") == ["echo", "$HOME", "${USER}"]
    assert split_words("ls *.txt ~/docs") == ["ls", "*.txt", "~/docs"]
    assert split_words('echo "$PATH"') == ["echo", "$PATH"]


def test_rule04_run_of_separators_separates_once():
    """Rule 4: Words are separated by runs of"""
    assert split_words("alpha   beta") == ["alpha", "beta"]
    assert split_words("x \t\n y\n\nz") == ["x", "y", "z"]


def test_rule11_touching_pieces_form_one_word():
    """Rule 11: Quoted and unquoted pieces that touch form one word"""
    assert split_words("pre'mid'post") == ["premidpost"]
    assert split_words('--name="John Smith" x') == ["--name=John Smith", "x"]
    assert split_words("'a b'\"c d\"") == ["a bc d"]


def test_rule12_empty_quoted_pair_yields_empty_word():
    """Rule 12: an empty quoted pair yields an empty word"""
    assert split_words('echo "" end') == ["echo", "", "end"]
    assert split_words("''") == [""]
    assert split_words("a '' ''") == ["a", "", ""]


def test_rule15_hash_inside_word_is_ordinary_text():
    """Rule 15: a '#' inside a word [...] is ordinary text"""
    assert split_words("issue#42 x") == ["issue#42", "x"]
    assert split_words("a# b") == ["a#", "b"]


def test_rule16_hash_inside_quotes_is_ordinary_text():
    """Rule 16: or inside quotes is ordinary text"""
    assert split_words("'x # y' z") == ["x # y", "z"]
    assert split_words('say "hi # there" now') == ["say", "hi # there", "now"]


def test_rule18_backslash_at_end_of_text_raises_value_error():
    """Rule 18: and so does a backslash at the very end of the text"""
    for text in ("one two\\", "\\"):
        with pytest.raises(ValueError):
            split_words(text)


def test_rule19_non_str_input_raises_type_error():
    """Rule 19: Non-str input raises TypeError"""
    for bad in (None, 42, ["ls", "-l"], ("a b",)):
        with pytest.raises(TypeError):
            split_words(bad)
