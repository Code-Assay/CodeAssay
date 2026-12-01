import pytest

from src.solution import Account

OPEN = {"type": "opened", "owner": "ann"}


def opened(*more):
    acc = Account()
    acc.apply(OPEN)
    for event in more:
        acc.apply(event)
    return acc


def test_replay_rebuilds_from_list():
    events = [OPEN, {"type": "deposited", "amount": 10}, {"type": "deposited", "amount": 5}, {"type": "closed"}]
    acc = Account.replay(events)
    assert acc.snapshot() == {"owner": "ann", "balance": 15, "status": "closed", "version": 4}
    assert acc.history() == events


def test_withdraw_exactly_balance_allowed_one_more_rejected():
    acc = opened({"type": "deposited", "amount": 10})
    with pytest.raises(ValueError):
        acc.apply({"type": "withdrawn", "amount": 11})
    assert acc.snapshot()["version"] == 2
    acc.apply({"type": "withdrawn", "amount": 10})
    assert acc.balance == 0
    assert acc.snapshot()["version"] == 3


def test_non_positive_amount_rejected_and_not_appended():
    acc = opened()
    with pytest.raises(ValueError):
        acc.apply({"type": "deposited", "amount": 0})
    with pytest.raises(ValueError):
        acc.apply({"type": "deposited", "amount": -5})
    with pytest.raises(ValueError):
        acc.apply({"type": "withdrawn", "amount": 0})
    assert acc.snapshot()["version"] == 1
    assert acc.balance == 0


def test_history_returns_a_copy():
    acc = opened({"type": "deposited", "amount": 5})
    h = acc.history()
    h.append({"type": "deposited", "amount": 100})
    h.clear()
    assert acc.snapshot()["version"] == 2
    assert acc.balance == 5
    assert acc.history() == [OPEN, {"type": "deposited", "amount": 5}]


def test_unknown_type_rejected():
    acc = opened()
    with pytest.raises(ValueError):
        acc.apply({"type": "transferred", "amount": 1})
    assert acc.snapshot()["version"] == 1


def test_replay_empty_list_and_invalid_sequence():
    fresh = Account.replay([])
    assert fresh.snapshot() == {"owner": None, "balance": 0, "status": "new", "version": 0}
    with pytest.raises(ValueError):
        Account.replay([{"type": "deposited", "amount": 5}])


def test_opened_without_owner_rejected_and_not_appended():
    acc = Account()
    with pytest.raises(ValueError):
        acc.apply({"type": "opened"})
    assert acc.snapshot() == {"owner": None, "balance": 0, "status": "new", "version": 0}
    acc.apply(OPEN)
    assert acc.owner == "ann"
