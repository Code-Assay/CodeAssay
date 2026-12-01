import json
import os


class LogStore:
    def __init__(self, path):
        self._path = path
        self._index = {}
        self._lines = 0
        if not os.path.exists(path):
            return
        with open(path, "r", encoding="utf-8") as fh:
            for number, line in enumerate(fh, start=1):
                self._lines += 1
                try:
                    record = json.loads(line)
                except ValueError:
                    raise ValueError(f"corrupt record at line {number}") from None
                if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
                    raise ValueError(f"corrupt record at line {number}")
                if "key" not in record or (record["op"] == "set" and "value" not in record):
                    raise ValueError(f"corrupt record at line {number}")
                if record["op"] == "set":
                    self._index[record["key"]] = record["value"]
                else:
                    self._index.pop(record["key"], None)

    def _append(self, record):
        with open(self._path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
        self._lines += 1

    def set(self, key, value):
        # Keep an independent JSON copy so later caller mutation cannot alter the store.
        value = json.loads(json.dumps(value))
        self._append({"op": "set", "key": key, "value": value})
        self._index[key] = value

    def get(self, key):
        value = self._index.get(key)
        return None if value is None else json.loads(json.dumps(value))

    def delete(self, key):
        if key not in self._index:
            return False
        self._append({"op": "del", "key": key})
        del self._index[key]
        return True

    def keys(self):
        return sorted(self._index)

    def compact(self):
        before = self._lines
        tmp = self._path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            for key in sorted(self._index):
                fh.write(json.dumps({"op": "set", "key": key, "value": self._index[key]}) + "\n")
        with open(tmp, "rb") as fh:
            os.fsync(fh.fileno())
        os.replace(tmp, self._path)
        self._lines = len(self._index)
        return before - self._lines
