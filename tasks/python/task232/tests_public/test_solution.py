import pytest

from src.solution import sign_url, verify_url

SECRET = b"k"
URL = "https://example.com/files/report.pdf?user=42"
SIG = "8ab110cb2fe9f1f190ae545dca236ebf538833aa39206afb885e8cba6a8553a7"
SIGNED = URL + "&expires=1700000000&sig=" + SIG


def test_url_without_query_uses_question_mark():
    signed = sign_url("https://example.com/a", b"s", 10)
    assert signed.startswith("https://example.com/a?expires=10&sig=")
    assert "&expires" not in signed
    assert verify_url(signed, b"s", 5) is True


def test_non_bytes_secret_raises_type_error():
    with pytest.raises(TypeError):
        sign_url(URL, "k", 1)
    with pytest.raises(TypeError):
        verify_url(SIGNED, "k", 1)


def test_negative_expires_raises_value_error():
    with pytest.raises(ValueError):
        sign_url(URL, SECRET, -1)
    zero = sign_url(URL, SECRET, 0)
    assert "&expires=0&sig=" in zero
    assert verify_url(zero, SECRET, 0) is True
    assert verify_url(zero, SECRET, 1) is False


def test_missing_or_duplicate_parameters_return_false():
    assert verify_url(URL, SECRET, 0) is False
    assert verify_url(URL + "&expires=1700000000", SECRET, 0) is False
    assert verify_url(URL + "&sig=" + SIG, SECRET, 0) is False
    assert verify_url(SIGNED + "&expires=1800000000", SECRET, 0) is False
    assert verify_url(SIGNED + "&sig=" + SIG, SECRET, 0) is False


def test_malformed_input_never_raises():
    assert verify_url("", SECRET, 0) is False
    assert verify_url("https://h/p?expires=abc&sig=" + SIG, SECRET, 0) is False
    assert verify_url("https://h/p?expires=&sig=&junk", SECRET, 0) is False
    assert verify_url("https://h/p?expires&sig", SECRET, 0) is False


def test_values_containing_equals_signs_are_compared_whole():
    signed = sign_url("https://example.com/p", b"k", 1700000000)
    assert verify_url(signed + "=junk", b"k", 1700000000) is False
    assert verify_url("https://example.com/p?expires=1700000000=x&sig=00", b"k", 0) is False


def test_huge_digit_strings_do_not_raise():
    assert verify_url("https://x/p?expires=" + "9" * 5000 + "&sig=ab", b"k", 1) is False
