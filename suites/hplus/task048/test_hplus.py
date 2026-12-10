from src.solution import check_password


def test_rule09_special_is_the_string_punctuation_set():
    r'''Rule 9: A character is "special" if it is in Python's string.punctuation set (!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~)'''
    for ch in "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~":
        assert check_password(ch)["has_special"], ch
    assert not check_password("ab cd")["has_special"]
    assert not check_password("9£")["has_special"]
