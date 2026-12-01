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
    if not expires.isascii() or not expires.isdigit() or len(expires) > 20:
        return False
    if int(expires) < now:
        return False
    expected = _signature(parts.path, pieces, expires, secret)
    return hmac.compare_digest(expected.encode("utf-8"), sig_values[0].encode("utf-8"))
