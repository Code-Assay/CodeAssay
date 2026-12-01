import base64
import hashlib
import math
import secrets


class SessionStore:
    """Expiring session tokens stored only as SHA-256 digests."""

    def __init__(self, ttl_seconds: float, token_bytes=None) -> None:
        if (isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float))
                or not math.isfinite(ttl_seconds) or ttl_seconds <= 0):
            raise ValueError("ttl_seconds must be a positive number")
        self._ttl = float(ttl_seconds)
        self._token_bytes = token_bytes or secrets.token_bytes
        self._sessions: dict[str, dict] = {}

    @staticmethod
    def _key(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    def _new_token(self) -> str:
        raw = self._token_bytes(24)
        return base64.urlsafe_b64encode(raw).decode().rstrip("=")

    def _live(self, token: str, now: float) -> dict | None:
        key = self._key(token)
        entry = self._sessions.get(key)
        if entry is None:
            return None
        if now >= entry["expires_at"]:
            del self._sessions[key]
            return None
        return entry

    def create(self, user_id, now: float) -> str:
        token = self._new_token()
        self._sessions[self._key(token)] = {"user_id": user_id, "expires_at": now + self._ttl}
        return token

    def get_user(self, token: str, now: float):
        entry = self._live(token, now)
        return None if entry is None else entry["user_id"]

    def rotate(self, token: str, now: float) -> str:
        entry = self._live(token, now)
        if entry is None:
            raise KeyError("unknown or expired token")
        del self._sessions[self._key(token)]
        return self.create(entry["user_id"], now)

    def revoke(self, token: str) -> bool:
        return self._sessions.pop(self._key(token), None) is not None

    def revoke_all(self, user_id) -> int:
        doomed = [k for k, e in self._sessions.items() if e["user_id"] == user_id]
        for k in doomed:
            del self._sessions[k]
        return len(doomed)

    def active_count(self, now: float) -> int:
        expired = [k for k, e in self._sessions.items() if now >= e["expires_at"]]
        for k in expired:
            del self._sessions[k]
        return len(self._sessions)
