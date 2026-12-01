# task232: Signed URL with Expiry

## Description

In src/solution.py implement two functions using only the Python standard library (hmac, hashlib, urllib.parse). Split a URL with urllib.parse.urlsplit; the query is the raw query string and its pieces are the substrings between & characters, each of the form name=value with no decoding. The canonical string for a URL is path + "?" + the pieces sorted as plain strings and joined by "&", followed by "|" + the decimal expires value, where the pieces include the expires piece and exclude every piece whose name is sig. The signature is the lowercase hex HMAC-SHA256 of the UTF-8 canonical string under the key `secret`. `sign_url(url: str, secret: bytes, expires_at: int) -> str` returns the URL with "expires=<expires_at>&sig=<hex>" appended to the query, joined with "&" when the URL already has a query and with "?" otherwise; every other part of the URL (scheme, host, path, fragment) is unchanged. It raises TypeError if `secret` is not bytes or bytearray and ValueError if `expires_at` is negative. `verify_url(signed_url: str, secret: bytes, now: int) -> bool` returns False when the expires or sig piece is missing or appears more than once, when expires is not a string of decimal digits, when expires < now, or when the recomputed signature does not equal sig; it returns True only when expires >= now and the signature matches. The signature comparison uses hmac.compare_digest. verify_url never raises for a malformed signed_url, including a URL that urlsplit rejects, a sig piece with non-ASCII characters, or an expires piece with non-ASCII digits (only the ASCII digits 0-9 count as decimal digits); it raises TypeError only when `secret` is not bytes or bytearray. Example: sign_url("https://example.com/files/report.pdf?user=42", b"k", 1700000000) has canonical string "/files/report.pdf?expires=1700000000&user=42|1700000000" and returns "https://example.com/files/report.pdf?user=42&expires=1700000000&sig=8ab110cb2fe9f1f190ae545dca236ebf538833aa39206afb885e8cba6a8553a7"; verify_url of that result with b"k" and now=1700000000 is True and with now=1700000001 is False.

## Reference solution (src/solution.py)

```python
"""HMAC-SHA256 signed URLs with an expiry timestamp."""

import hashlib
import hmac
from urllib.parse import urlsplit, urlunsplit


def _pieces(query: str) -> list:
    return [p for p in query.split("&") if p] if query else []


def _name(piece: str) -> str:
    return piece.split("=", 1)[0]


def _signature(path: str, pieces: list, expires: str, secret: bytes) -> str:
    kept = sorted(p for p in pieces if _name(p) != "sig")
    canonical = path + "?" + "&".join(kept) + "|" + expires
    return hmac.new(bytes(secret), canonical.encode("utf-8"), hashlib.sha256).hexdigest()


def sign_url(url: str, secret: bytes, expires_at: int) -> str:
    if not isinstance(secret, (bytes, bytearray)):
        raise TypeError("secret must be bytes")
    if expires_at < 0:
        raise ValueError("expires_at must be >= 0")
    parts = urlsplit(url)
    expires = str(expires_at)
    pieces = _pieces(parts.query) + ["expires=" + expires]
    sig = _signature(parts.path, pieces, expires, secret)
    suffix = "expires=" + expires + "&sig=" + sig
    query = parts.query + "&" + suffix if parts.query else suffix
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))


def verify_url(signed_url: str, secret: bytes, now: int) -> bool:
    if not isinstance(secret, (bytes, bytearray)):
        raise TypeError("secret must be bytes")
    try:
        parts = urlsplit(signed_url)
    except ValueError:
        return False
    pieces = _pieces(parts.query)
    expires_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "expires"]
    sig_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "sig"]
    if len(expires_values) != 1 or len(sig_values) != 1:
        return False
    expires = expires_values[0]
    if not expires.isascii() or not expires.isdigit():
        return False
    if int(expires) < now:
        return False
    expected = _signature(parts.path, pieces, expires, secret)
    return hmac.compare_digest(expected.encode("utf-8"), sig_values[0].encode("utf-8"))
```

## Full test suite (tests/test_solution.py)

```python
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
```
