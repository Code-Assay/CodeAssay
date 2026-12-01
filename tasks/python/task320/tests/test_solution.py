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
