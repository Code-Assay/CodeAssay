import pytest

from src.solution import Account


def test_rule01_apply_returns_none():
    """Rule 1: apply(event: dict) -> None"""
    acc = Account()
    assert acc.apply({"type": "opened", "owner": "kim"}) is None
    assert acc.apply({"type": "deposited", "amount": 8}) is None
    assert acc.apply({"type": "withdrawn", "amount": 3}) is None
    assert acc.apply({"type": "closed"}) is None


def test_rule13_deposit_amount_must_be_greater_than_zero():
    """Rule 13: a deposit [...] amount must be greater than 0"""
    acc = Account()
    acc.apply({"type": "opened", "owner": "kim"})
    acc.apply({"type": "deposited", "amount": 40})
    for amount in (0, -3, -0.25):
        with pytest.raises(ValueError):
            acc.apply({"type": "deposited", "amount": amount})


def test_rule14_withdrawal_amount_must_be_greater_than_zero():
    """Rule 14: or withdrawal amount must be greater than 0"""
    acc = Account()
    acc.apply({"type": "opened", "owner": "kim"})
    acc.apply({"type": "deposited", "amount": 40})
    for amount in (0, -2, -40.5):
        with pytest.raises(ValueError):
            acc.apply({"type": "withdrawn", "amount": amount})


def test_rule16_withdrawing_exactly_the_balance_is_allowed():
    """Rule 16: (withdrawing exactly the balance is allowed)"""
    acc = Account()
    acc.apply({"type": "opened", "owner": "kim"})
    acc.apply({"type": "deposited", "amount": 12.5})
    acc.apply({"type": "withdrawn", "amount": 12.5})
    assert acc.balance == 0
    acc.apply({"type": "deposited", "amount": 30})
    acc.apply({"type": "withdrawn", "amount": 7})
    acc.apply({"type": "withdrawn", "amount": 23})
    assert acc.balance == 0


def test_rule18_unknown_type_raises_value_error():
    """Rule 18: an unknown type is rejected"""
    acc = Account()
    acc.apply({"type": "opened", "owner": "kim"})
    acc.apply({"type": "deposited", "amount": 9})
    for event in ({"type": "refunded", "amount": 4}, {"type": "frozen"}, {"type": "interest", "amount": 1}):
        with pytest.raises(ValueError):
            acc.apply(event)


def test_rule21_opened_without_owner_key_raises_value_error():
    """Rule 21: an 'opened' event without an 'owner' key is rejected"""
    with pytest.raises(ValueError):
        Account().apply({"type": "opened"})
    with pytest.raises(ValueError):
        Account().apply({"type": "opened", "name": "kim"})


def test_rule22_changing_the_returned_history_does_not_change_the_account():
    """Rule 22: history() -> list[dict] returns a new list [...] so changing the returned list does not change the account"""
    first = {"type": "opened", "owner": "kim"}
    second = {"type": "deposited", "amount": 9}
    acc = Account()
    acc.apply(first)
    acc.apply(second)
    returned = acc.history()
    assert isinstance(returned, list)
    returned.pop()
    returned.insert(0, {"type": "deposited", "amount": 500})
    assert acc.balance == 9
    assert acc.snapshot()["version"] == 2
    assert acc.history() == [first, second]
    del returned[:]
    assert acc.owner == "kim"
    assert acc.history() == [first, second]


def test_rule23_history_holds_the_applied_events():
    """Rule 23: holding the applied events"""
    opened = {"type": "opened", "owner": "kim"}
    acc = Account()
    acc.apply(opened)
    assert acc.history() == [{"type": "opened", "owner": "kim"}]
    deposited = {"type": "deposited", "amount": 6}
    closed = {"type": "closed"}
    acc.apply(deposited)
    acc.apply(closed)
    held = acc.history()
    assert len(held) == 3
    for event in (opened, deposited, closed):
        assert event in held


def test_rule24_history_is_in_the_order_of_the_calls():
    """Rule 24: in order"""
    events = [
        {"type": "opened", "owner": "kim"},
        {"type": "deposited", "amount": 6},
        {"type": "deposited", "amount": 2},
        {"type": "withdrawn", "amount": 7},
        {"type": "closed"},
    ]
    acc = Account()
    for event in events:
        acc.apply(event)
    assert acc.history() == events


def test_rule25_replay_applies_each_event():
    """Rule 25: builds a new account by applying each event in order"""
    events = [
        {"type": "opened", "owner": "lee"},
        {"type": "deposited", "amount": 20},
        {"type": "withdrawn", "amount": 5},
        {"type": "deposited", "amount": 1},
    ]
    acc = Account.replay(events)
    assert isinstance(acc, Account)
    assert acc.owner == "lee"
    assert acc.balance == 16
    assert acc.status == "open"
    assert acc.history() == events
    with pytest.raises(ValueError):
        Account.replay([{"type": "opened", "owner": "lee"}, {"type": "deposited", "amount": 5}, {"type": "withdrawn", "amount": 6}])
    with pytest.raises(ValueError):
        Account.replay([{"type": "opened", "owner": "lee"}, {"type": "closed"}, {"type": "deposited", "amount": 1}])
    fresh = Account.replay([])
    assert fresh.owner is None
    assert fresh.balance == 0
    assert fresh.status == "new"
