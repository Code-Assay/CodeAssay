import base64
import hashlib
import hmac
import struct

import pytest

from src.solution import AuthenticationError, decrypt_field, encrypt_field, keystream

KEY = b"k" * 16
NONCE = b"n" * 12


def test_worked_example():
    token = encrypt_field("hi", KEY, NONCE)
    assert decrypt_field(token, KEY) == "hi"
    raw = base64.urlsafe_b64decode(token)
    assert len(raw) == 12 + 2 + 16
    for i in range(len(raw)):
        flipped = bytearray(raw)
        flipped[i] ^= 0x01
        with pytest.raises(AuthenticationError):
            decrypt_field(base64.urlsafe_b64encode(bytes(flipped)).decode(), KEY)


def test_keystream_blocks_follow_specification():
    block0 = hmac.new(KEY, NONCE + struct.pack(">Q", 0), hashlib.sha256).digest()
    block1 = hmac.new(KEY, NONCE + struct.pack(">Q", 1), hashlib.sha256).digest()
    assert keystream(KEY, NONCE, 32) == block0
    assert keystream(KEY, NONCE, 40) == block0 + block1[:8]
    assert keystream(KEY, NONCE, 0) == b""


def test_key_and_nonce_validation():
    with pytest.raises(TypeError):
        encrypt_field("x", "k" * 16, NONCE)
    with pytest.raises(ValueError):
        encrypt_field("x", b"short", NONCE)
    with pytest.raises(TypeError):
        encrypt_field("x", KEY, "n" * 12)
    with pytest.raises(ValueError):
        encrypt_field("x", KEY, b"n" * 11)
    with pytest.raises(TypeError):
        encrypt_field(b"bytes", KEY, NONCE)


def test_ciphertext_is_xor_of_plaintext_and_keystream():
    token = encrypt_field("abc", KEY, NONCE)
    raw = base64.urlsafe_b64decode(token)
    ciphertext = raw[12:-16]
    assert bytes(a ^ b for a, b in zip(ciphertext, keystream(KEY, NONCE, 3))) == b"abc"
    assert raw[:12] == NONCE


def test_empty_plaintext_and_unicode_round_trip():
    assert decrypt_field(encrypt_field("", KEY, NONCE), KEY) == ""
    text = "héllo 日本 🎉"
    assert decrypt_field(encrypt_field(text, KEY, NONCE), KEY) == text


def test_wrong_key_and_short_or_malformed_tokens():
    token = encrypt_field("secret", KEY, NONCE)
    with pytest.raises(AuthenticationError):
        decrypt_field(token, b"j" * 16)
    with pytest.raises(AuthenticationError):
        decrypt_field(base64.urlsafe_b64encode(b"x" * 27).decode(), KEY)
    with pytest.raises(AuthenticationError):
        decrypt_field("not base64!!", KEY)


def test_different_nonces_give_different_tokens_and_both_decrypt():
    a = encrypt_field("same", KEY, b"a" * 12)
    b = encrypt_field("same", KEY, b"b" * 12)
    assert a != b
    assert decrypt_field(a, KEY) == "same" and decrypt_field(b, KEY) == "same"


def test_tag_is_verified_before_decryption_with_invalid_utf8_payload():
    ciphertext = bytes(a ^ b for a, b in zip(b"\xff\xfe", keystream(KEY, NONCE, 2)))
    tag = hmac.new(KEY, NONCE + ciphertext, hashlib.sha256).digest()[:16]
    token = base64.urlsafe_b64encode(NONCE + ciphertext + tag).decode()
    with pytest.raises(AuthenticationError):
        decrypt_field(token, KEY)


def test_keystream_length_validation():
    with pytest.raises(ValueError):
        keystream(KEY, NONCE, -1)
    with pytest.raises(ValueError):
        keystream(KEY, NONCE, True)


def test_long_plaintext_spans_many_blocks():
    text = "x" * 1000
    token = encrypt_field(text, KEY, NONCE)
    assert decrypt_field(token, KEY) == text
    assert len(base64.urlsafe_b64decode(token)) == 12 + 1000 + 16


def test_authentication_error_is_value_error_and_padding_kept():
    assert issubclass(AuthenticationError, ValueError)
    token = encrypt_field("a", KEY, NONCE)
    assert token.endswith("=") or len(base64.urlsafe_b64decode(token)) % 3 == 0


def test_keystream_blocks_use_increasing_counters():
    key, nonce = b"k" * 16, b"n" * 12
    expected = b"".join(hmac.new(key, nonce + struct.pack(">Q", i), hashlib.sha256).digest() for i in range(3))
    assert keystream(key, nonce, 80) == expected[:80]
    assert keystream(key, nonce, 64) == expected[:64]


def test_bytearray_inputs_and_other_nonce_lengths_are_rejected():
    key, nonce = b"k" * 16, b"n" * 12
    token = encrypt_field("hi", key, nonce)
    with pytest.raises(TypeError):
        keystream(bytearray(key), nonce, 4)
    with pytest.raises(TypeError):
        encrypt_field("hi", key, bytearray(nonce))
    with pytest.raises(TypeError):
        decrypt_field(token, bytearray(key))
    for bad in (16, 0, True, 12.0):
        with pytest.raises(ValueError):
            decrypt_field(token, key, nonce_length=bad)
