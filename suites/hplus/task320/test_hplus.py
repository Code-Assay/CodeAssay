import pytest

from src.solution import UnitOfWork


def test_rule02_register_commit_and_rollback_return_none():
    """Rule 2: register_new(self, key, value) -> None [...] register_dirty(self, key, value) -> None [...] register_removed(self, key) -> None [...] commit(self) -> None [...] rollback(self) -> None"""
    uow = UnitOfWork({"p": 1, "q": 2})
    assert uow.register_new("r", 3) is None
    assert uow.register_dirty("p", 10) is None
    assert uow.register_removed("q") is None
    assert uow.commit() is None
    assert uow.rollback() is None


def test_rule04_register_new_rejects_a_key_of_the_store():
    """Rule 4: it raises KeyError when the key is in the store"""
    uow = UnitOfWork({"x": 10, "y": 20})
    with pytest.raises(KeyError):
        uow.register_new("y", 99)
    with pytest.raises(KeyError):
        UnitOfWork({7: "seven"}).register_new(7, "other")
    with pytest.raises(KeyError):
        UnitOfWork({"n": None}).register_new("n", 1)


def test_rule05_register_new_rejects_a_key_already_pending_as_new():
    """Rule 5: or is already pending as new"""
    uow = UnitOfWork({"x": 10})
    uow.register_new("k", 1)
    with pytest.raises(KeyError):
        uow.register_new("k", 1)
    uow.register_new(("t", 2), None)
    with pytest.raises(KeyError):
        uow.register_new(("t", 2), "again")


def test_rule06_dirty_on_a_key_pending_as_new_replaces_its_value():
    """Rule 6: for a key pending as new it replaces the pending value"""
    store = {"old": 0}
    uow = UnitOfWork(store)
    uow.register_new("fresh", "first")
    uow.register_dirty("fresh", "second")
    uow.register_dirty("fresh", "third")
    uow.commit()
    assert store == {"old": 0, "fresh": "third"}


def test_rule09_register_dirty_rejects_an_unknown_key():
    """Rule 9: register_dirty [...] it raises KeyError for an unknown key"""
    uow = UnitOfWork({"p": 1})
    with pytest.raises(KeyError):
        uow.register_dirty("missing", 5)
    with pytest.raises(KeyError):
        UnitOfWork({}).register_dirty(0, "zero")


def test_rule10_register_dirty_rejects_a_key_pending_removal():
    """Rule 10: or for a key pending removal"""
    uow = UnitOfWork({"p": 1, "q": 2})
    uow.register_removed("q")
    with pytest.raises(KeyError):
        uow.register_dirty("q", 7)
    other = UnitOfWork({3: "three"})
    other.register_removed(3)
    with pytest.raises(KeyError):
        other.register_dirty(3, "drei")


def test_rule13_removal_discards_the_pending_dirty_value():
    """Rule 13: and discards any pending dirty value"""
    uow = UnitOfWork({"p": 1, "q": 2, "r": 3})
    uow.register_dirty("q", 20)
    uow.register_dirty("r", 30)
    uow.register_removed("q")
    assert uow.pending()["dirty"] == ["r"]


def test_rule14_register_removed_rejects_an_unknown_key():
    """Rule 14: register_removed [...] it raises KeyError for an unknown key"""
    uow = UnitOfWork({"p": 1})
    with pytest.raises(KeyError):
        uow.register_removed("missing")
    with pytest.raises(KeyError):
        UnitOfWork({}).register_removed(0)


def test_rule15_register_removed_rejects_a_key_already_pending_removal():
    """Rule 15: or a key already pending removal"""
    uow = UnitOfWork({"p": 1, "q": 2})
    uow.register_removed("p")
    with pytest.raises(KeyError):
        uow.register_removed("p")
    other = UnitOfWork({3: "three"})
    other.register_removed(3)
    with pytest.raises(KeyError):
        other.register_removed(3)


def test_rule19_commit_removes_the_keys_marked_removed():
    """Rule 19: applies all pending changes to the store [...] then removed"""
    store = {"p": 1, "q": 2, "r": 3}
    uow = UnitOfWork(store)
    uow.register_removed("p")
    uow.register_removed("r")
    uow.commit()
    assert store == {"q": 2}
    single = {"only": None}
    uow = UnitOfWork(single)
    uow.register_removed("only")
    uow.commit()
    assert single == {}


def test_rule28_exception_in_the_with_block_rolls_back():
    """Rule 28: and an exception rolls back"""
    store = {"p": 1, "q": 2}
    uow = UnitOfWork(store)
    try:
        with uow:
            uow.register_dirty("p", 100)
            uow.register_removed("q")
            uow.register_new("r", 3)
            raise ValueError("stop")
    except ValueError:
        pass
    assert store == {"p": 1, "q": 2}
    uow.commit()
    assert store == {"p": 1, "q": 2}


def test_rule29_exception_in_the_with_block_propagates():
    """Rule 29: and propagates"""

    class Stop(Exception):
        pass

    with pytest.raises(Stop):
        with UnitOfWork({"p": 1}):
            raise Stop("stop")
    with pytest.raises(ZeroDivisionError):
        with UnitOfWork({}):
            1 / 0
