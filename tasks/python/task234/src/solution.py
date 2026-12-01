"""API keys stored as SHA-256 hashes with a short lookup fragment."""

import base64
import hashlib
import hmac
import re
import secrets

_PREFIX_RE = re.compile(r"[a-z]{2,10}")


def _hash(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def issue_key(prefix: str, rng=secrets.token_bytes) -> tuple:
    if not isinstance(prefix, str):
        raise TypeError("prefix must be str")
    if not _PREFIX_RE.fullmatch(prefix):
        raise ValueError("prefix must match ^[a-z]{2,10}$")
    raw = rng(24)
    body = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    key = prefix + "_" + body
    record = {"prefix": prefix, "lookup": body[:8], "hash": _hash(key)}
    return key, record


def _matching_index(key: str, records: list):
    if not isinstance(key, str) or "_" not in key:
        return None
    prefix, body = key.split("_", 1)
    lookup = body[:8]
    digest = _hash(key)
    for i, record in enumerate(records):
        if record.get("prefix") != prefix or record.get("lookup") != lookup:
            continue
        if hmac.compare_digest(digest, str(record.get("hash", ""))):
            return i
    return None


def verify_key(key: str, records: list) -> bool:
    return _matching_index(key, records) is not None


def revoke(records: list, key: str) -> bool:
    index = _matching_index(key, records)
    if index is None:
        return False
    del records[index]
    return True
