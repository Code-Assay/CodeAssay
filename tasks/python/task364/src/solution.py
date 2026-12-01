import hashlib
import hmac
import struct


class KeyRing:
    """Versioned HMAC keys with rotation and retirement."""

    def __init__(self) -> None:
        self._keys: dict = {}      # version -> secret
        self._retired: set = set()

    def add_key(self, version: int, secret: bytes) -> None:
        if isinstance(version, bool) or not isinstance(version, int) or not 1 <= version <= 0xFFFFFFFF:
            raise ValueError("version must be an int from 1 to 2**32 - 1")
        if version in self._keys:
            raise ValueError(f"version {version} already registered")
        if not isinstance(secret, (bytes, bytearray)):
            raise TypeError("secret must be bytes")
        if not secret:
            raise ValueError("secret must not be empty")
        self._keys[version] = bytes(secret)

    def rotate(self, version: int, secret: bytes) -> None:
        self.add_key(version, secret)

    def retire(self, version: int) -> None:
        if version not in self._keys:
            raise KeyError(version)
        self._retired.add(version)

    def active_versions(self) -> list:
        return sorted(v for v in self._keys if v not in self._retired)

    def all_versions(self) -> list:
        return sorted(self._keys)

    def current(self) -> int:
        active = self.active_versions()
        if not active:
            raise RuntimeError("no active key")
        return active[-1]

    def _mac(self, version: int, message: bytes) -> bytes:
        return hmac.new(self._keys[version], message, hashlib.sha256).digest()

    def sign(self, message: bytes) -> bytes:
        if not isinstance(message, (bytes, bytearray)):
            raise TypeError("message must be bytes")
        version = self.current()
        return struct.pack(">I", version) + self._mac(version, bytes(message))

    def verify(self, message: bytes, signature: bytes) -> bool:
        if not isinstance(message, (bytes, bytearray)) or not isinstance(signature, (bytes, bytearray)):
            raise TypeError("message and signature must be bytes")
        signature = bytes(signature)
        if len(signature) < 36:
            return False
        version = struct.unpack(">I", signature[:4])[0]
        if version not in self._keys:
            return False
        return hmac.compare_digest(self._mac(version, bytes(message)), signature[4:36])
