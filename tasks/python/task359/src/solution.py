import hashlib
import hmac
import secrets

SCHEME = "pbkdf2-sha256"


def _derive(password: str, salt: bytes, iterations: int) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, dklen=32)


def hash_password(password: str, scheme: str = SCHEME, iterations: int = 200000, salt=None, rng=None) -> str:
    if scheme != SCHEME:
        raise ValueError(f"unsupported scheme: {scheme!r}")
    if not isinstance(password, str) or not password:
        raise ValueError("password must be a non-empty str")
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1000:
        raise ValueError("iterations must be an int >= 1000")
    if salt is None:
        salt = (rng or secrets.token_bytes)(16)
    if not isinstance(salt, bytes):
        raise TypeError("salt must be bytes")
    key = _derive(password, salt, iterations)
    return f"{SCHEME}${iterations}${salt.hex()}${key.hex()}"


def _parse(stored: str) -> tuple:
    if not isinstance(stored, str):
        raise ValueError("stored hash must be a str")
    parts = stored.split("$")
    if len(parts) != 4 or parts[0] != SCHEME or not parts[1].isdigit():
        raise ValueError("malformed stored hash")
    try:
        salt, key = bytes.fromhex(parts[2]), bytes.fromhex(parts[3])
    except ValueError:
        raise ValueError("malformed stored hash") from None
    return int(parts[1]), salt, key


def verify_password(password: str, stored: str) -> bool:
    iterations, salt, key = _parse(stored)
    if not isinstance(password, str):
        raise TypeError("password must be a str")
    return hmac.compare_digest(_derive(password, salt, iterations), key)


def needs_rehash(stored: str, iterations: int = 200000) -> bool:
    return _parse(stored)[0] < iterations


def verify_and_upgrade(password: str, stored: str, iterations: int = 200000, rng=None) -> tuple:
    if not verify_password(password, stored):
        return False, None
    if not needs_rehash(stored, iterations):
        return True, None
    return True, hash_password(password, iterations=iterations, rng=rng)
