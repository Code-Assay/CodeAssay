import threading
from collections import OrderedDict
from typing import Any, Callable


class LRUCache:
    def __init__(self, capacity: int) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive int")
        self.capacity = capacity
        self._data: OrderedDict = OrderedDict()
        self._lock = threading.Lock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def _lookup(self, key: Any) -> tuple[bool, Any]:
        if key in self._data:
            self._hits += 1
            self._data.move_to_end(key)
            return True, self._data[key]
        self._misses += 1
        return False, None

    def _store(self, key: Any, value: Any) -> None:
        if key in self._data:
            self._data.move_to_end(key)
        elif len(self._data) >= self.capacity:
            self._data.popitem(last=False)
            self._evictions += 1
        self._data[key] = value

    def get(self, key: Any) -> Any:
        with self._lock:
            return self._lookup(key)[1]

    def put(self, key: Any, value: Any) -> None:
        with self._lock:
            self._store(key, value)

    def delete(self, key: Any) -> bool:
        with self._lock:
            if key in self._data:
                del self._data[key]
                return True
            return False

    def clear(self) -> None:
        with self._lock:
            self._data.clear()

    def stats(self) -> dict:
        with self._lock:
            return {
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "size": len(self._data),
            }

    def get_or_compute(self, key: Any, fn: Callable[[], Any]) -> Any:
        if not callable(fn):
            raise TypeError("fn must be callable")
        with self._lock:
            found, value = self._lookup(key)
            if found:
                return value
            value = fn()
            self._store(key, value)
            return value
