import json
import os


class JsonLogWriter:
    def __init__(self, path: str, max_lines: int, backups: int):
        for name, value, low in (("max_lines", max_lines, 1), ("backups", backups, 0)):
            if isinstance(value, bool) or not isinstance(value, int) or value < low:
                raise ValueError(f"{name} must be an int >= {low}")
        self.path = path
        self.max_lines = max_lines
        self.backups = backups
        self._lines = self._count_lines(path)

    @staticmethod
    def _count_lines(path: str) -> int:
        if not os.path.exists(path):
            return 0
        with open(path, "r", encoding="utf-8") as fh:
            return sum(1 for _ in fh)

    def _backup(self, k: int) -> str:
        return f"{self.path}.{k}"

    def _rotate(self) -> None:
        if self.backups == 0:
            os.remove(self.path)
        else:
            last = self._backup(self.backups)
            if os.path.exists(last):
                os.remove(last)
            for k in range(self.backups - 1, 0, -1):
                if os.path.exists(self._backup(k)):
                    os.replace(self._backup(k), self._backup(k + 1))
            os.replace(self.path, self._backup(1))
        self._lines = 0

    def write(self, record: dict, now: int) -> None:
        if not isinstance(record, dict):
            raise TypeError("record must be a dict")
        payload = dict(record)
        payload["ts"] = now
        try:
            line = json.dumps(payload, sort_keys=True)
        except ValueError as exc:
            raise TypeError(f"record cannot be serialized: {exc}") from None
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
        self._lines += 1
        if self._lines >= self.max_lines:
            self._rotate()

    def _read_file(self, path: str) -> list:
        records = []
        if not os.path.exists(path):
            return records
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                try:
                    records.append(json.loads(line))
                except ValueError:
                    raise ValueError(f"invalid JSON line in {path}") from None
        return records

    def read_all(self) -> list:
        records = []
        for k in range(self.backups, 0, -1):
            records.extend(self._read_file(self._backup(k)))
        records.extend(self._read_file(self.path))
        return records

    def count(self) -> int:
        return self._count_lines(self.path)
