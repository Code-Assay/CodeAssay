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


def test_rollback_leaves_store_untouched():
    store = {"a": 1}
    uow = UnitOfWork(store)
    uow.register_new("b", 2)
    uow.register_dirty("a", 9)
    uow.register_removed("a")
    uow.rollback()
    assert store == {"a": 1}
    assert uow.pending() == EMPTY


def test_context_manager_commits_on_normal_exit():
    store = {"a": 1}
    with UnitOfWork(store) as uow:
        uow.register_new("b", 2)
        uow.register_dirty("a", 10)
        assert store == {"a": 1}
    assert store == {"a": 10, "b": 2}
    assert uow.pending() == EMPTY


def test_pending_lists_are_sorted():
    uow = UnitOfWork({"m": 1, "k": 2, "z": 3})
    uow.register_new("q", 0)
    uow.register_new("b", 0)
    uow.register_dirty("z", 1)
    uow.register_dirty("k", 1)
    uow.register_removed("m")
    assert uow.pending() == {"new": ["b", "q"], "dirty": ["k", "z"], "removed": ["m"]}


def test_removing_a_new_key_drops_it():
    store = {"a": 1}
    uow = UnitOfWork(store)
    uow.register_new("b", 2)
    uow.register_removed("b")
    assert uow.pending() == EMPTY
    uow.commit()
    assert store == {"a": 1}


def test_non_dict_store_raises_type_error():
    with pytest.raises(TypeError):
        UnitOfWork([("a", 1)])
    with pytest.raises(TypeError):
        UnitOfWork(None)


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
