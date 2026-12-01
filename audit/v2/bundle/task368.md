# task368: Encrypted Field Codec

## Description

Implement class AuthenticationError(ValueError), keystream(key: bytes, nonce: bytes, length: int) -> bytes, encrypt_field(plaintext: str, key: bytes, nonce: bytes) -> str, and decrypt_field(token: str, key: bytes, nonce_length: int = 12) -> str, using only the standard library. This construction exists for the exercise and is not a substitute for an authenticated cipher from a vetted library. keystream concatenates blocks hmac-sha256(key, nonce + counter) where counter is the 8-byte big-endian block index starting at 0, and returns the first length bytes; length must be an int >= 0 (bool excluded, ValueError). encrypt_field XORs the UTF-8 plaintext with a keystream of the same length, computes tag = hmac-sha256(key, nonce + ciphertext)[:16], and returns base64.urlsafe_b64encode(nonce + ciphertext + tag) decoded as ASCII, with padding kept. decrypt_field decodes the token (any decoding error or a token shorter than nonce_length + 16 bytes raises AuthenticationError), splits nonce, ciphertext, and tag, verifies the tag with hmac.compare_digest before decrypting (mismatch raises AuthenticationError), and returns the decrypted UTF-8 text (invalid UTF-8 raises AuthenticationError). key must be bytes of at least 16 bytes and nonce must be bytes of exactly 12 bytes (TypeError for anything that is not bytes, bytearray included, ValueError for a wrong length); plaintext must be a str (TypeError). decrypt_field's nonce_length exists for symmetry with the token layout and must be 12, the only size the keystream accepts; any other value raises ValueError before the token is decoded. Example: with key b'k' * 16 and nonce b'n' * 12, decrypt_field(encrypt_field('hi', key, nonce), key) == 'hi', the token decodes to 12 + 2 + 16 bytes, and flipping any byte of the decoded token before re-encoding it makes decrypt_field raise AuthenticationError.

## Reference solution (src/solution.py)

```python
import base64
import hashlib
import hmac
import struct


class AuthenticationError(ValueError):
    """The token failed authentication or is malformed."""


def _check_key(key: bytes) -> bytes:
    if not isinstance(key, bytes):
        raise TypeError("key must be bytes")
    if len(key) < 16:
        raise ValueError("key must be at least 16 bytes")
    return key


def _check_nonce(nonce: bytes) -> bytes:
    if not isinstance(nonce, bytes):
        raise TypeError("nonce must be bytes")
    if len(nonce) != 12:
        raise ValueError("nonce must be exactly 12 bytes")
    return nonce


def keystream(key: bytes, nonce: bytes, length: int) -> bytes:
    key = _check_key(key)
    nonce = _check_nonce(nonce)
    if isinstance(length, bool) or not isinstance(length, int) or length < 0:
        raise ValueError("length must be an int >= 0")
    out = bytearray()
    counter = 0
    while len(out) < length:
        out += hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
        counter += 1
    return bytes(out[:length])


def _tag(key: bytes, nonce: bytes, ciphertext: bytes) -> bytes:
    return hmac.new(key, nonce + ciphertext, hashlib.sha256).digest()[:16]


def encrypt_field(plaintext: str, key: bytes, nonce: bytes) -> str:
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a str")
    key = _check_key(key)
    nonce = _check_nonce(nonce)
    data = plaintext.encode("utf-8")
    stream = keystream(key, nonce, len(data))
    ciphertext = bytes(a ^ b for a, b in zip(data, stream))
    return base64.urlsafe_b64encode(nonce + ciphertext + _tag(key, nonce, ciphertext)).decode("ascii")


def decrypt_field(token: str, key: bytes, nonce_length: int = 12) -> str:
    key = _check_key(key)
    if isinstance(nonce_length, bool) or not isinstance(nonce_length, int) or nonce_length != 12:
        raise ValueError("nonce_length must be 12, the only nonce size the keystream accepts")
    try:
        raw = base64.urlsafe_b64decode(token)
    except (ValueError, TypeError):
        raise AuthenticationError("token is not valid base64url") from None
    if len(raw) < nonce_length + 16:
        raise AuthenticationError("token too short")
    nonce, ciphertext, tag = raw[:nonce_length], raw[nonce_length:-16], raw[-16:]
    if not hmac.compare_digest(_tag(key, nonce, ciphertext), tag):
        raise AuthenticationError("authentication failed")
    stream = keystream(key, nonce, len(ciphertext))
    try:
        return bytes(a ^ b for a, b in zip(ciphertext, stream)).decode("utf-8")
    except UnicodeDecodeError:
        raise AuthenticationError("decrypted bytes are not valid UTF-8") from None
```

## Full test suite (tests/test_solution.py)

```python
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
```
