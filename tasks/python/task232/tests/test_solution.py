import pytest

from src.solution import sign_url, verify_url

SECRET = b"k"
URL = "https://example.com/files/report.pdf?user=42"
SIG = "8ab110cb2fe9f1f190ae545dca236ebf538833aa39206afb885e8cba6a8553a7"
SIGNED = URL + "&expires=1700000000&sig=" + SIG


def test_example_from_description():
    assert sign_url(URL, SECRET, 1700000000) == SIGNED
    assert verify_url(SIGNED, SECRET, 1700000000) is True


def test_url_without_query_uses_question_mark():
    signed = sign_url("https://example.com/a", b"s", 10)
    assert signed.startswith("https://example.com/a?expires=10&sig=")
    assert "&expires" not in signed
    assert verify_url(signed, b"s", 5) is True


def test_expiry_boundaries():
    assert verify_url(SIGNED, SECRET, 1699999999) is True
    assert verify_url(SIGNED, SECRET, 1700000000) is True
    assert verify_url(SIGNED, SECRET, 1700000001) is False


def test_non_bytes_secret_raises_type_error():
    with pytest.raises(TypeError):
        sign_url(URL, "k", 1)
    with pytest.raises(TypeError):
        verify_url(SIGNED, "k", 1)


def test_tampered_signature_or_query_is_rejected():
    flipped = SIGNED[:-1] + ("0" if SIGNED[-1] != "0" else "1")
    assert verify_url(flipped, SECRET, 0) is False
    assert verify_url(SIGNED.replace("user=42", "user=43"), SECRET, 0) is False
    assert verify_url(SIGNED.replace("expires=1700000000", "expires=1700000001"), SECRET, 0) is False
    assert verify_url(SIGNED, b"K", 0) is False


def test_negative_expires_raises_value_error():
    with pytest.raises(ValueError):
        sign_url(URL, SECRET, -1)
    zero = sign_url(URL, SECRET, 0)
    assert "&expires=0&sig=" in zero
    assert verify_url(zero, SECRET, 0) is True
    assert verify_url(zero, SECRET, 1) is False


def test_query_order_does_not_change_signature():
    a = sign_url("https://h/p?b=2&a=1", SECRET, 7)
    b = sign_url("https://h/p?a=1&b=2", SECRET, 7)
    assert a.rsplit("sig=", 1)[1] == b.rsplit("sig=", 1)[1]
    assert verify_url(a, SECRET, 7) is True
    assert verify_url(b, SECRET, 7) is True


def test_missing_or_duplicate_parameters_return_false():
    assert verify_url(URL, SECRET, 0) is False
    assert verify_url(URL + "&expires=1700000000", SECRET, 0) is False
    assert verify_url(URL + "&sig=" + SIG, SECRET, 0) is False
    assert verify_url(SIGNED + "&expires=1800000000", SECRET, 0) is False
    assert verify_url(SIGNED + "&sig=" + SIG, SECRET, 0) is False


def test_path_and_fragment_are_signed_or_preserved():
    signed = sign_url("https://h/p#frag", SECRET, 3)
    assert signed.endswith("#frag")
    assert verify_url(signed, SECRET, 3) is True
    assert verify_url(signed.replace("/p", "/q"), SECRET, 3) is False


def test_malformed_input_never_raises():
    assert verify_url("", SECRET, 0) is False
    assert verify_url("https://h/p?expires=abc&sig=" + SIG, SECRET, 0) is False
    assert verify_url("https://h/p?expires=&sig=&junk", SECRET, 0) is False
    assert verify_url("https://h/p?expires&sig", SECRET, 0) is False


def test_unsplittable_url_non_ascii_sig_and_unicode_digits_return_false():
    assert verify_url("http://[", b"k", 0) is False
    assert verify_url("https://example.com/p?expires=1&sig=\u00e9", b"k", 0) is False
    assert verify_url("https://example.com/p?expires=\u00b2&sig=00", b"k", 0) is False


def test_values_containing_equals_signs_are_compared_whole():
    signed = sign_url("https://example.com/p", b"k", 1700000000)
    assert verify_url(signed + "=junk", b"k", 1700000000) is False
    assert verify_url("https://example.com/p?expires=1700000000=x&sig=00", b"k", 0) is False


def test_expires_value_is_taken_whole_even_when_it_contains_an_equals_sign():
    import hashlib
    import hmac

    pieces = ["expires=1700000000=x"]
    canonical = "/p?" + "&".join(sorted(pieces)) + "|" + "1700000000"
    sig = hmac.new(b"k", canonical.encode("utf-8"), hashlib.sha256).hexdigest()
    assert verify_url("https://example.com/p?expires=1700000000=x&sig=" + sig, b"k", 0) is False


def test_huge_digit_strings_do_not_raise():
    assert verify_url("https://x/p?expires=" + "9" * 5000 + "&sig=ab", b"k", 1) is False
