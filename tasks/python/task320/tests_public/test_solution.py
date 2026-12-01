import pytest

from src.solution import UnitOfWork

EMPTY = {"new": [], "dirty": [], "removed": []}


def test_new_dirty_removed_commit_together():
    store = {"a": 1, "b": 2, "c": 3}
    uow = UnitOfWork(store)
    uow.register_new("d", 4)
    uow.register_dirty("b", 20)
    uow.register_removed("c")
    assert store == {"a": 1, "b": 2, "c": 3}
    uow.commit()
    assert store == {"a": 1, "b": 20, "d": 4}


def test_register_new_rejects_existing_and_pending_keys():
    uow = UnitOfWork({"a": 1})
    with pytest.raises(KeyError):
        uow.register_new("a", 5)
    uow.register_new("b", 2)
    with pytest.raises(KeyError):
        uow.register_new("b", 3)
    assert uow.pending() == {"new": ["b"], "dirty": [], "removed": []}


def test_context_manager_rolls_back_and_propagates():
    store = {"a": 1}
    with pytest.raises(RuntimeError):
        with UnitOfWork(store) as uow:
            uow.register_new("b", 2)
            uow.register_removed("a")
            raise RuntimeError("boom")
    assert store == {"a": 1}
    assert uow.pending() == EMPTY


def test_dirty_and_removed_unknown_key_raise_key_error():
    uow = UnitOfWork({"a": 1})
    with pytest.raises(KeyError):
        uow.register_dirty("x", 1)
    with pytest.raises(KeyError):
        uow.register_removed("x")
    assert uow.pending() == EMPTY


def test_double_removal_and_dirty_on_removed_raise():
    uow = UnitOfWork({"a": 1})
    uow.register_dirty("a", 5)
    uow.register_removed("a")
    assert uow.pending() == {"new": [], "dirty": [], "removed": ["a"]}
    with pytest.raises(KeyError):
        uow.register_removed("a")
    with pytest.raises(KeyError):
        uow.register_dirty("a", 6)


def test_dirty_on_new_key_replaces_pending_value():
    store = {}
    uow = UnitOfWork(store)
    uow.register_new("b", 2)
    uow.register_dirty("b", 3)
    assert uow.pending() == {"new": ["b"], "dirty": [], "removed": []}
    uow.commit()
    assert store == {"b": 3}
