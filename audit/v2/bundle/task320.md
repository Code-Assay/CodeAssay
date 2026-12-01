# task320: Unit of Work

## Description

Implement class UnitOfWork(store: dict), which tracks pending changes to a dict-backed store and applies them only on commit; a non-dict store raises TypeError. A key is known when it is in the store or is pending as new. register_new(self, key, value) -> None records a new key; it raises KeyError when the key is in the store or is already pending as new. register_dirty(self, key, value) -> None records a new value for a known key: for a key pending as new it replaces the pending value; for a store key it records the value, replacing any earlier dirty value; it raises KeyError for an unknown key or for a key pending removal. register_removed(self, key) -> None drops a key pending as new without touching the store; for a store key it marks the key removed and discards any pending dirty value; it raises KeyError for an unknown key or a key already pending removal. Reading the store during the unit of work shows the unchanged data. commit(self) -> None applies all pending changes to the store in the order new, then dirty, then removed, and then clears the tracking; rollback(self) -> None clears the tracking without touching the store. pending(self) -> dict returns {'new': [...], 'dirty': [...], 'removed': [...]} with each list holding sorted keys. The class is a context manager: __enter__ returns the unit of work, a normal exit commits, and an exception rolls back and propagates. Example: store = {'a': 1}; uow = UnitOfWork(store); uow.register_dirty('a', 2); store['a'] == 1; uow.commit(); store['a'] == 2.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import UnitOfWork

EMPTY = {"new": [], "dirty": [], "removed": []}


def test_worked_example():
    store = {"a": 1}
    uow = UnitOfWork(store)
    uow.register_dirty("a", 2)
    assert store["a"] == 1
    uow.commit()
    assert store["a"] == 2


def test_new_dirty_removed_commit_together():
    store = {"a": 1, "b": 2, "c": 3}
    uow = UnitOfWork(store)
    uow.register_new("d", 4)
    uow.register_dirty("b", 20)
    uow.register_removed("c")
    assert store == {"a": 1, "b": 2, "c": 3}
    uow.commit()
    assert store == {"a": 1, "b": 20, "d": 4}


def test_rollback_leaves_store_untouched():
    store = {"a": 1}
    uow = UnitOfWork(store)
    uow.register_new("b", 2)
    uow.register_dirty("a", 9)
    uow.register_removed("a")
    uow.rollback()
    assert store == {"a": 1}
    assert uow.pending() == EMPTY


def test_register_new_rejects_existing_and_pending_keys():
    uow = UnitOfWork({"a": 1})
    with pytest.raises(KeyError):
        uow.register_new("a", 5)
    uow.register_new("b", 2)
    with pytest.raises(KeyError):
        uow.register_new("b", 3)
    assert uow.pending() == {"new": ["b"], "dirty": [], "removed": []}


def test_context_manager_commits_on_normal_exit():
    store = {"a": 1}
    with UnitOfWork(store) as uow:
        uow.register_new("b", 2)
        uow.register_dirty("a", 10)
        assert store == {"a": 1}
    assert store == {"a": 10, "b": 2}
    assert uow.pending() == EMPTY


def test_context_manager_rolls_back_and_propagates():
    store = {"a": 1}
    with pytest.raises(RuntimeError):
        with UnitOfWork(store) as uow:
            uow.register_new("b", 2)
            uow.register_removed("a")
            raise RuntimeError("boom")
    assert store == {"a": 1}
    assert uow.pending() == EMPTY


def test_pending_lists_are_sorted():
    uow = UnitOfWork({"m": 1, "k": 2, "z": 3})
    uow.register_new("q", 0)
    uow.register_new("b", 0)
    uow.register_dirty("z", 1)
    uow.register_dirty("k", 1)
    uow.register_removed("m")
    assert uow.pending() == {"new": ["b", "q"], "dirty": ["k", "z"], "removed": ["m"]}


def test_dirty_and_removed_unknown_key_raise_key_error():
    uow = UnitOfWork({"a": 1})
    with pytest.raises(KeyError):
        uow.register_dirty("x", 1)
    with pytest.raises(KeyError):
        uow.register_removed("x")
    assert uow.pending() == EMPTY


def test_removing_a_new_key_drops_it():
    store = {"a": 1}
    uow = UnitOfWork(store)
    uow.register_new("b", 2)
    uow.register_removed("b")
    assert uow.pending() == EMPTY
    uow.commit()
    assert store == {"a": 1}


def test_double_removal_and_dirty_on_removed_raise():
    uow = UnitOfWork({"a": 1})
    uow.register_dirty("a", 5)
    uow.register_removed("a")
    assert uow.pending() == {"new": [], "dirty": [], "removed": ["a"]}
    with pytest.raises(KeyError):
        uow.register_removed("a")
    with pytest.raises(KeyError):
        uow.register_dirty("a", 6)


def test_non_dict_store_raises_type_error():
    with pytest.raises(TypeError):
        UnitOfWork([("a", 1)])
    with pytest.raises(TypeError):
        UnitOfWork(None)


def test_dirty_on_new_key_replaces_pending_value():
    store = {}
    uow = UnitOfWork(store)
    uow.register_new("b", 2)
    uow.register_dirty("b", 3)
    assert uow.pending() == {"new": ["b"], "dirty": [], "removed": []}
    uow.commit()
    assert store == {"b": 3}


def test_commit_clears_tracking_and_second_commit_is_noop():
    store = {"a": 1}
    uow = UnitOfWork(store)
    uow.register_dirty("a", 2)
    uow.commit()
    assert uow.pending() == EMPTY
    store["a"] = 7
    uow.commit()
    assert store == {"a": 7}
    uow.register_dirty("a", 8)
    uow.register_dirty("a", 9)
    uow.commit()
    assert store == {"a": 9}
```
