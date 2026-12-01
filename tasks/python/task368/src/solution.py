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
