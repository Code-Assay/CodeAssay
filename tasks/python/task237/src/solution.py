"""Lamport style hash chain one-time passwords."""

import hashlib
import hmac
import re

_HEX64 = re.compile(r"[0-9a-fA-F]{64}")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _check_hex(value: str) -> str:
    if not isinstance(value, str) or not _HEX64.fullmatch(value):
        raise ValueError("value must be 64 hex characters")
    return value.lower()


def generate_chain(seed: bytes, n: int) -> list:
    if not isinstance(seed, (bytes, bytearray)):
        raise TypeError("seed must be bytes")
    if n < 1:
        raise ValueError("n must be >= 1")
    chain = [_sha256_hex(bytes(seed))]
    while len(chain) < n:
        chain.append(_sha256_hex(bytes.fromhex(chain[-1])))
    return chain


class OTPVerifier:
    def __init__(self, anchor_hex: str):
        self.anchor = _check_hex(anchor_hex)

    def verify(self, candidate_hex: str) -> bool:
        candidate = _check_hex(candidate_hex)
        digest = _sha256_hex(bytes.fromhex(candidate))
        if hmac.compare_digest(digest, self.anchor):
            self.anchor = candidate
            return True
        return False
