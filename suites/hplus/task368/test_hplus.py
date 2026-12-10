import base64
import hashlib
import hmac

import pytest

from src.solution import AuthenticationError, decrypt_field, encrypt_field, keystream

KEY = b"0123456789abcdef"
NONCE = b"unique-nonce"


def block(key, nonce, index):
    return hmac.new(key, nonce + index.to_bytes(8, "big"), hashlib.sha256).digest()


def test_rule02_keystream_returns_bytes():
    """Rule 2: keystream(key: bytes, nonce: bytes, length: int) -> bytes"""
    for length in (0, 5, 32, 70):
        assert isinstance(keystream(KEY, NONCE, length), bytes)


def test_rule03_first_block_is_hmac_of_nonce_and_counter_zero():
    """Rule 3: keystream concatenates blocks hmac-sha256(key, nonce + counter)

    Rule 4: where counter is the 8-byte [...] block index

    Rule 6: starting at 0
    """
    assert bytes(keystream(KEY, NONCE, 32)) == block(KEY, NONCE, 0)
    other_key, other_nonce = b"another key of 21 b.", b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b"
    assert bytes(keystream(other_key, other_nonce, 32)) == block(other_key, other_nonce, 0)


def test_rule05_counter_of_later_blocks_is_big_endian():
    """Rule 5: big-endian"""
    stream = bytes(keystream(KEY, NONCE, 128))
    assert stream[32:64] == block(KEY, NONCE, 1)
    assert stream[64:96] == block(KEY, NONCE, 2)
    assert stream[96:128] == block(KEY, NONCE, 3)


def test_rule07_keystream_has_exactly_length_bytes():
    """Rule 7: and returns the first length bytes"""
    whole = bytes(keystream(KEY, NONCE, 96))
    assert len(whole) == 96
    for length in (1, 7, 31, 33, 50, 65):
        part = bytes(keystream(KEY, NONCE, length))
        assert len(part) == length
        assert part == whole[:length]


def test_rule08_length_that_is_not_an_int_raises_value_error():
    """Rule 8: length must be an int [...] ValueError)"""
    for bad in (2.5, "8", None):
        with pytest.raises(ValueError):
            keystream(KEY, NONCE, bad)


def test_rule13_tag_is_hmac_of_nonce_and_ciphertext():
    """Rule 13: computes tag = hmac-sha256(key, nonce + ciphertext)"""
    for text in ("ledger entry", "", "x" * 40):
        raw = base64.urlsafe_b64decode(encrypt_field(text, KEY, NONCE))
        nonce, ciphertext, tag = raw[:12], raw[12:-16], raw[-16:]
        assert tag == hmac.new(KEY, nonce + ciphertext, hashlib.sha256).digest()[:16]


def test_rule16_token_uses_the_url_safe_alphabet():
    """Rule 16: base64.urlsafe_b64encode"""
    key, nonce = b"field-key-0123456789", b"nonce-000042"
    for i in range(12):
        token = encrypt_field("field-%d" % i, key, nonce)
        assert "+" not in token
        assert "/" not in token


def test_rule19_token_that_cannot_be_decoded_raises_authentication_error():
    """Rule 19: decrypt_field decodes the token (any decoding error [...] raises AuthenticationError)"""
    for bad in ("A" * 41, "QUJD" * 10 + "QU", "c2VjcmV0" * 5 + "c2V"):
        with pytest.raises(AuthenticationError):
            decrypt_field(bad, KEY)


def test_rule20_token_shorter_than_nonce_and_tag_raises_authentication_error():
    """Rule 20: or a token shorter than nonce_length + 16 bytes raises AuthenticationError"""
    for size in (0, 12, 16, 27):
        with pytest.raises(AuthenticationError):
            decrypt_field(base64.urlsafe_b64encode(b"\x07" * size).decode("ascii"), KEY)
    # 27 bytes: a nonce of 12 bytes followed by the last 15 bytes of the tag of an empty ciphertext.
    # The first byte of that tag is equal to the last byte of this nonce.
    nonce = b"\x01" * 11 + b"J"
    tag = hmac.new(KEY, nonce, hashlib.sha256).digest()[:16]
    raw = nonce + tag[1:]
    assert len(raw) == 27
    with pytest.raises(AuthenticationError):
        decrypt_field(base64.urlsafe_b64encode(raw).decode("ascii"), KEY)


def test_rule23_valid_tag_with_invalid_utf8_raises_authentication_error():
    """Rule 23: (invalid UTF-8 raises AuthenticationError)"""
    for payload in (b"\xc3\x28", b"\x80abc", b"ok\xe2\x82"):
        ciphertext = bytes(a ^ b for a, b in zip(payload, keystream(KEY, NONCE, len(payload))))
        tag = hmac.new(KEY, NONCE + ciphertext, hashlib.sha256).digest()[:16]
        token = base64.urlsafe_b64encode(NONCE + ciphertext + tag).decode("ascii")
        with pytest.raises(AuthenticationError):
            decrypt_field(token, KEY)


def test_rule24_key_that_is_not_bytes_raises_type_error():
    """Rule 24: key must be bytes [...] (TypeError for anything that is not bytes"""
    with pytest.raises(TypeError):
        keystream("0123456789abcdef", NONCE, 0)
    with pytest.raises(TypeError):
        keystream("0123456789abcdef", NONCE, 5)
    with pytest.raises(TypeError):
        keystream(None, NONCE, 5)
    with pytest.raises(TypeError):
        decrypt_field(encrypt_field("abc", KEY, NONCE), "0123456789abcdef")


def test_rule26_nonce_that_is_not_bytes_raises_type_error():
    """Rule 26: nonce must be bytes [...] (TypeError for anything that is not bytes"""
    with pytest.raises(TypeError):
        keystream(KEY, "unique-nonce", 0)
    with pytest.raises(TypeError):
        keystream(KEY, "unique-nonce", 5)
    with pytest.raises(TypeError):
        keystream(KEY, None, 5)
    with pytest.raises(TypeError):
        encrypt_field("", KEY, "unique-nonce")
