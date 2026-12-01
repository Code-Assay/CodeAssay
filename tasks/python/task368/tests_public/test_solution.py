import base64
import hashlib
import hmac
import struct

import pytest

from src.solution import AuthenticationError, decrypt_field, encrypt_field, keystream

KEY = b"k" * 16
NONCE = b"n" * 12


def test_keystream_blocks_follow_specification():
    block0 = hmac.new(KEY, NONCE + struct.pack(">Q", 0), hashlib.sha256).digest()
    block1 = hmac.new(KEY, NONCE + struct.pack(">Q", 1), hashlib.sha256).digest()
    assert keystream(KEY, NONCE, 32) == block0
    assert keystream(KEY, NONCE, 40) == block0 + block1[:8]
    assert keystream(KEY, NONCE, 0) == b""


def test_ciphertext_is_xor_of_plaintext_and_keystream():
    token = encrypt_field("abc", KEY, NONCE)
    raw = base64.urlsafe_b64decode(token)
    ciphertext = raw[12:-16]
    assert bytes(a ^ b for a, b in zip(ciphertext, keystream(KEY, NONCE, 3))) == b"abc"
    assert raw[:12] == NONCE


def test_wrong_key_and_short_or_malformed_tokens():
    token = encrypt_field("secret", KEY, NONCE)
    with pytest.raises(AuthenticationError):
        decrypt_field(token, b"j" * 16)
    with pytest.raises(AuthenticationError):
        decrypt_field(base64.urlsafe_b64encode(b"x" * 27).decode(), KEY)
    with pytest.raises(AuthenticationError):
        decrypt_field("not base64!!", KEY)


def test_tag_is_verified_before_decryption_with_invalid_utf8_payload():
    ciphertext = bytes(a ^ b for a, b in zip(b"\xff\xfe", keystream(KEY, NONCE, 2)))
    tag = hmac.new(KEY, NONCE + ciphertext, hashlib.sha256).digest()[:16]
    token = base64.urlsafe_b64encode(NONCE + ciphertext + tag).decode()
    with pytest.raises(AuthenticationError):
        decrypt_field(token, KEY)


def test_long_plaintext_spans_many_blocks():
    text = "x" * 1000
    token = encrypt_field(text, KEY, NONCE)
    assert decrypt_field(token, KEY) == text
    assert len(base64.urlsafe_b64decode(token)) == 12 + 1000 + 16


def test_keystream_blocks_use_increasing_counters():
    key, nonce = b"k" * 16, b"n" * 12
    expected = b"".join(hmac.new(key, nonce + struct.pack(">Q", i), hashlib.sha256).digest() for i in range(3))
    assert keystream(key, nonce, 80) == expected[:80]
    assert keystream(key, nonce, 64) == expected[:64]
