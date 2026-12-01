from typing import Any


class UnitOfWork:
    def __init__(self, store: dict) -> None:
        if not isinstance(store, dict):
            raise TypeError("store must be a dict")
        self._store = store
        self._new: dict[Any, Any] = {}
        self._dirty: dict[Any, Any] = {}
        self._removed: set[Any] = set()

    def register_new(self, key: Any, value: Any) -> None:
        if key in self._store or key in self._new:
            raise KeyError(key)
        self._new[key] = value

    def register_dirty(self, key: Any, value: Any) -> None:
        if key in self._new:
            self._new[key] = value
        elif key in self._store and key not in self._removed:
            self._dirty[key] = value
        else:
            raise KeyError(key)

    def register_removed(self, key: Any) -> None:
        if key in self._new:
            del self._new[key]
        elif key in self._store and key not in self._removed:
            self._removed.add(key)
            self._dirty.pop(key, None)
        else:
            raise KeyError(key)

    def commit(self) -> None:
        for key, value in self._new.items():
            self._store[key] = value
        for key, value in self._dirty.items():
            self._store[key] = value
        for key in self._removed:
            self._store.pop(key, None)
        self.rollback()

    def rollback(self) -> None:
        self._new.clear()
        self._dirty.clear()
        self._removed.clear()

    def pending(self) -> dict:
        return {
            "new": sorted(self._new),
            "dirty": sorted(self._dirty),
            "removed": sorted(self._removed),
        }

    def __enter__(self) -> "UnitOfWork":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        return False
