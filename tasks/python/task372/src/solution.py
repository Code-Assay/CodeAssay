import hashlib
import hmac


def _expected(body: bytes, secret: bytes, timestamp: int) -> str:
    return hmac.new(bytes(secret), str(timestamp).encode("ascii") + b"." + bytes(body), hashlib.sha256).hexdigest()


def _check_bytes(value, name: str) -> None:
    if not isinstance(value, (bytes, bytearray)):
        raise TypeError(f"{name} must be bytes")


def sign_webhook(body: bytes, secret: bytes, timestamp: int) -> str:
    _check_bytes(body, "body")
    _check_bytes(secret, "secret")
    if isinstance(timestamp, bool) or not isinstance(timestamp, int):
        raise TypeError("timestamp must be an int")
    return f"t={timestamp},v1={_expected(body, secret, timestamp)}"


def verify_webhook(header: str, body: bytes, secret: bytes, now: int, tolerance: int = 300) -> bool:
    if not isinstance(header, str):
        raise TypeError("header must be a str")
    _check_bytes(body, "body")
    _check_bytes(secret, "secret")
    if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
        raise ValueError("tolerance must be a non-negative int")
    timestamp = None
    candidates = []
    for pair in header.split(","):
        key, sep, value = pair.strip().partition("=")
        if not sep:
            continue
        key, value = key.strip(), value.strip()
        if key == "t":
            timestamp = value
        elif key == "v1":
            candidates.append(value)
    if timestamp is None or not timestamp.isascii() or not timestamp.isdigit() or len(timestamp) > 20:
        return False
    stamp = int(timestamp)
    if abs(now - stamp) > tolerance:
        return False
    expected = _expected(body, secret, stamp)
    return any(hmac.compare_digest(expected.encode("ascii"), candidate.encode("utf-8")) for candidate in candidates)
