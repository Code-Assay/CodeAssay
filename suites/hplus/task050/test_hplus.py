from src.solution import unique_char_count


def test_rule03_keys_follow_first_appearance():
    """Rule 3: with keys ordered by first appearance in s"""
    assert list(unique_char_count("zebra").keys()) == ["z", "e", "b", "r", "a"]
    assert list(unique_char_count("programming").keys()) == ["p", "o", "a", "i", "n"]
    assert list(unique_char_count("mom, dad!").keys()) == ["o", ",", " ", "a", "!"]
