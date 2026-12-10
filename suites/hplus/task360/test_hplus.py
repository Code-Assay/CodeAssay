import base64
import hashlib
import hmac

import pytest

from src.solution import BadSignature, sign_cookie, unsign_cookie


def _decode(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def test_rule03_parts_use_the_url_safe_alphabet():
    """Rule 3: base64url means base64.urlsafe_b64encode"""
    # the bytes of "???" end in the character 63 of the alphabet, those of "??>" in the character 62
    assert sign_cookie("???", b"k", 1).split(".")[0] == "Pz8_"
    assert sign_cookie("??>", b"k", 1).split(".")[0] == "Pz8-"
    for now in range(40, 48):
        cookie = sign_cookie("???", b"k", now)
        assert "+" not in cookie and "/" not in cookie


def test_rule06_value_part_holds_the_utf8_bytes():
    """Rule 6: the UTF-8 value"""
    assert _decode(sign_cookie("été", b"k", 1).split(".")[0]) == b"\xc3\xa9t\xc3\xa9"
    assert _decode(sign_cookie("漢", b"key", 9).split(".")[0]) == b"\xe6\xbc\xa2"


def test_rule07_timestamp_part_holds_eight_bytes():
    """Rule 7: the 8-byte [...] timestamp now"""
    for now in (0, 5, 70000, 2**40):
        assert len(_decode(sign_cookie("v", b"k", now).split(".")[1])) == 8


def test_rule08_timestamp_part_is_big_endian():
    """Rule 8: big-endian"""
    for now in (5, 70000, 2**40 + 3):
        raw = _decode(sign_cookie("v", b"k", now).split(".")[1])
        assert int.from_bytes(raw, "big") == now


def test_rule09_third_part_is_hmac_sha256_of_the_first_two_parts():
    """Rule 9: the HMAC-SHA256 [...] over the ASCII bytes of the first two parts joined by '.'"""
    for value, secret, now in (("user=7", b"topsecret", 123456), ("", b"\x00\x01", 0)):
        p0, p1, p2 = sign_cookie(value, secret, now).split(".")
        digest = hmac.new(secret, f"{p0}.{p1}".encode("ascii"), hashlib.sha256).digest()
        assert p2 == base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def test_rule11_sign_cookie_validates_max_age():
    """Rule 11: The max_age argument of sign_cookie is accepted for symmetry and validated"""
    sign_cookie("v", b"k", 10, max_age=30)
    with pytest.raises(ValueError):
        sign_cookie("v", b"k", 10, max_age=-5)
    with pytest.raises(ValueError):
        sign_cookie("v", b"k", 10, -3600)


def test_rule12_max_age_does_not_change_the_cookie():
    """Rule 12: but not embedded"""
    plain = sign_cookie("user=7", b"k", 500)
    assert sign_cookie("user=7", b"k", 500, max_age=60) == plain
    assert sign_cookie("user=7", b"k", 500, max_age=0) == plain
    assert sign_cookie("user=7", b"k", 500, 86400) == plain


def test_rule13_cookie_without_exactly_three_parts_raises_bad_signature():
    """Rule 13: unsign_cookie splits on '.', requires exactly three parts [...] (otherwise BadSignature)"""
    c = sign_cookie("v", b"k", 4)
    p0, p1, p2 = c.split(".")
    for bad in (p0, f"{p0}.{p1}", f"{c}.{p2}", f"{c}.AAAA", f"{c}."):
        with pytest.raises(BadSignature):
            unsign_cookie(bad, b"k", 4)


def test_rule15_third_part_outside_ascii_raises_bad_signature():
    """Rule 15: the signature part included"""
    p0, p1, p2 = sign_cookie("user=7", b"k", 4).split(".")
    for sig in (p2[:-1] + "ä", "中文", "Ω" * 43):
        with pytest.raises(BadSignature):
            unsign_cookie(f"{p0}.{p1}.{sig}", b"k", 4)


def test_rule17_without_max_age_a_cookie_does_not_expire():
    """Rule 17: when max_age is not None"""
    c = sign_cookie("user=7", b"k", 10)
    assert unsign_cookie(c, b"k", 10) == "user=7"
    assert unsign_cookie(c, b"k", 10 + 10**12) == "user=7"
    assert unsign_cookie(c, b"k", 2**63, max_age=None) == "user=7"


def test_rule19_timestamp_in_the_future_is_accepted():
    """Rule 19: (a timestamp in the future is accepted)"""
    c = sign_cookie("user=7", b"k", 9000)
    assert unsign_cookie(c, b"k", 8999, max_age=0) == "user=7"
    assert unsign_cookie(c, b"k", 1, max_age=5) == "user=7"
    assert unsign_cookie(c, b"k", 0) == "user=7"


def test_rule21_secret_that_is_not_bytes_raises_type_error():
    """Rule 21: Non-bytes secret [...] raises TypeError"""
    c = sign_cookie("v", b"k", 4)
    for secret in ("secret", None, 7, ["k"]):
        with pytest.raises(TypeError):
            sign_cookie("v", secret, 4)
        with pytest.raises(TypeError):
            unsign_cookie(c, secret, 4)


def test_rule23_value_or_cookie_that_is_not_str_raises_type_error():
    """Rule 23: non-str value or cookie raises TypeError"""
    for value in (b"user=7", None, ["v"]):
        with pytest.raises(TypeError):
            sign_cookie(value, b"k", 4)
    c = sign_cookie("v", b"k", 4)
    for cookie in (c.encode("ascii"), 12345, [c]):
        with pytest.raises(TypeError):
            unsign_cookie(cookie, b"k", 4)


def test_rule24_negative_max_age_raises_value_error():
    """Rule 24: negative max_age [...] raises ValueError"""
    c = sign_cookie("v", b"k", 100)
    # now lies before the timestamp, so the error cannot come from the age of the cookie
    with pytest.raises(ValueError):
        unsign_cookie(c, b"k", 50, max_age=-10)
    with pytest.raises(ValueError):
        unsign_cookie(c, b"k", 0, max_age=-1)


def test_rule25_now_that_is_not_an_int_raises_value_error():
    """Rule 25: non-int now [...] raises ValueError"""
    c = sign_cookie("v", b"k", 4)
    for now in (4.5, "4", None):
        with pytest.raises(ValueError):
            sign_cookie("v", b"k", now)
        with pytest.raises(ValueError):
            unsign_cookie(c, b"k", now)


def test_rule26_now_outside_the_range_raises_value_error():
    """Rule 26: or now outside 0 to 2**64 - 1 raises ValueError"""
    c = sign_cookie("v", b"k", 4)
    for now in (-7, 2**64 + 5, 2**80):
        with pytest.raises(ValueError):
            sign_cookie("v", b"k", now)
        with pytest.raises(ValueError):
            unsign_cookie(c, b"k", now)
