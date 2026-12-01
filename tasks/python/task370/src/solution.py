import hashlib
import json

GENESIS = "0" * 64
_FIELDS = ("index", "actor", "action", "details", "timestamp")


def _digest(previous_hash: str, entry: dict) -> str:
    body = json.dumps({k: entry[k] for k in _FIELDS}, sort_keys=True)
    return hashlib.sha256((previous_hash + body).encode("utf-8")).hexdigest()


class AuditLog:
    def __init__(self) -> None:
        self._entries: list = []

    def append(self, actor: str, action: str, details: dict, now: int) -> str:
        if not isinstance(actor, str) or not actor or not isinstance(action, str) or not action:
            raise ValueError("actor and action must be non-empty str")
        if not isinstance(details, dict):
            raise TypeError("details must be a dict")
        try:
            json.dumps(details, sort_keys=True)
        except (TypeError, ValueError) as exc:
            raise TypeError("details must be JSON-serializable") from exc
        previous = self._entries[-1]["hash"] if self._entries else GENESIS
        entry = {"index": len(self._entries), "actor": actor, "action": action, "details": details,
                 "timestamp": now, "previous_hash": previous}
        entry["hash"] = _digest(previous, entry)
        self._entries.append(entry)
        return entry["hash"]

    def entries(self) -> list:
        return self._entries

    def verify(self) -> tuple:
        previous = GENESIS
        for index, entry in enumerate(self._entries):
            if entry.get("previous_hash") != previous or entry.get("hash") != _digest(previous, entry):
                return False, index
            previous = entry["hash"]
        return True, None

    def export(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as fh:
            for entry in self._entries:
                fh.write(json.dumps(entry, sort_keys=True) + "\n")

    @classmethod
    def load(cls, path: str) -> "AuditLog":
        log = cls()
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    log._entries.append(json.loads(line))
        ok, bad = log.verify()
        if not ok:
            raise ValueError(f"hash chain broken at index {bad}")
        return log
