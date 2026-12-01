import hashlib
import hmac
import unicodedata


def _encode(token) -> bytes:
    if not isinstance(token, str):
        raise TypeError("token must be a str")
    if not token:
        raise ValueError("token must not be empty")
    return unicodedata.normalize("NFC", token).encode("utf-8")


def compare_tokens(a: str, b: str) -> bool:
    if not isinstance(a, str) or not isinstance(b, str):
        raise TypeError("tokens must be str")
    return hmac.compare_digest(unicodedata.normalize("NFC", a).encode("utf-8"),
                               unicodedata.normalize("NFC", b).encode("utf-8"))


class TokenSet:
    """Membership over token digests with a comparator that runs for every entry."""

    def __init__(self, tokens: list, comparator=hmac.compare_digest) -> None:
        self._comparator = comparator
        self._digests: list = []
        for token in tokens:
            self.add(token)

    @staticmethod
    def _digest(token) -> bytes:
        return hashlib.sha256(_encode(token)).digest()

    def _matches(self, digest: bytes) -> list:
        return [int(bool(self._comparator(stored, digest))) for stored in self._digests]

    def contains(self, token) -> bool:
        found = 0
        for hit in self._matches(self._digest(token)):
            found |= hit
        return bool(found)

    def add(self, token) -> bool:
        digest = self._digest(token)
        if any(self._matches(digest)):
            return False
        self._digests.append(digest)
        return True

    def remove(self, token) -> bool:
        digest = self._digest(token)
        hits = self._matches(digest)
        for index, hit in enumerate(hits):
            if hit:
                del self._digests[index]
                return True
        return False

    def __len__(self) -> int:
        return len(self._digests)
