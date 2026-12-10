from src.solution import is_palindrome


def test_rule02_digits_are_kept():
    """Rule 2: after keeping only ASCII alphanumeric characters ([A-Za-z0-9])"""
    assert not is_palindrome("1a2")
    assert not is_palindrome("race4car7")
    assert is_palindrome("4kk4")


def test_rule03_letters_are_lowercased():
    """Rule 3: and lowercasing them"""
    assert is_palindrome("Noon")
    assert is_palindrome("RaceCar")
    assert is_palindrome("aBcCbA")


def test_rule04_spaces_are_ignored():
    """Rule 4: all other characters (spaces [...] are ignored"""
    assert is_palindrome("ab a")
    assert is_palindrome("taco cat")
    assert is_palindrome("  nurses run")


def test_rule06_non_ascii_characters_are_ignored():
    """Rule 6: and any non-ASCII characters such as accented letters) are ignored"""
    assert is_palindrome("abéa")  # a, b, e with acute accent, a
    assert is_palindrome("ñaba")  # n with tilde, a, b, a
    assert is_palindrome("aλba")  # a, Greek lambda, b, a


def test_rule07_empty_string_returns_true():
    """Rule 7: The empty string [...] returns True"""
    assert is_palindrome("")


def test_rule09_worked_example():
    """Rule 9: Example: is_palindrome("A man, a plan, a canal: Panama") -> True"""
    assert is_palindrome("A man, a plan, a canal: Panama")
