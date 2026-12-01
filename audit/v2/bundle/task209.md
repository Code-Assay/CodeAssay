# task209: Event-Sourced Account

## Description

Implement an event sourced bank account. Account() starts with no events. apply(event: dict) -> None validates the event, then appends it to the internal event list; the properties owner, balance, and status are always derived by replaying the stored events and never stored separately. An event is a dict with a 'type' key: {'type': 'opened', 'owner': str} sets the owner and makes status 'open'; {'type': 'deposited', 'amount': number} adds amount to the balance; {'type': 'withdrawn', 'amount': number} subtracts amount; {'type': 'closed'} makes status 'closed'. Before any event owner is None, balance is 0, and status is 'new'. Rules, each raising ValueError and appending nothing: the first event must be 'opened'; a second 'opened' is not allowed; a deposit or withdrawal amount must be greater than 0; a withdrawal amount greater than the current balance is rejected (withdrawing exactly the balance is allowed); any event after 'closed' is rejected; an unknown type is rejected; an amount that is NaN or infinite is rejected; an 'opened' event without an 'owner' key is rejected. history() -> list[dict] returns a new list holding the applied events in order, so changing the returned list does not change the account. Account.replay(events: list[dict]) -> Account is a classmethod that builds a new account by applying each event in order, so an invalid sequence raises ValueError and an empty list gives a fresh account. snapshot() -> dict returns {'owner': owner, 'balance': balance, 'status': status, 'version': number of applied events}. For example, acc = Account(); acc.apply({'type': 'opened', 'owner': 'ann'}); acc.apply({'type': 'deposited', 'amount': 50}); acc.apply({'type': 'withdrawn', 'amount': 20}) gives acc.snapshot() == {'owner': 'ann', 'balance': 30, 'status': 'open', 'version': 3}.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import math


class Account:
    def __init__(self) -> None:
        self._events: list[dict] = []

    @classmethod
    def replay(cls, events: list[dict]) -> "Account":
        account = cls()
        for event in events:
            account.apply(event)
        return account

    @property
    def owner(self):
        for event in self._events:
            if event["type"] == "opened":
                return event["owner"]
        return None

    @property
    def balance(self):
        total = 0
        for event in self._events:
            if event["type"] == "deposited":
                total += event["amount"]
            elif event["type"] == "withdrawn":
                total -= event["amount"]
        return total

    @property
    def status(self) -> str:
        if not self._events:
            return "new"
        return "closed" if self._events[-1]["type"] == "closed" else "open"

    def apply(self, event: dict) -> None:
        kind = event.get("type")
        if self.status == "closed":
            raise ValueError("account is closed")
        if self.status == "new" and kind != "opened":
            raise ValueError("first event must be 'opened'")
        if kind == "opened":
            if self.status != "new":
                raise ValueError("account already opened")
            if "owner" not in event:
                raise ValueError("opened event requires an owner")
        elif kind in ("deposited", "withdrawn"):
            amount = event.get("amount")
            if amount is None or math.isnan(amount) or math.isinf(amount) or amount <= 0:
                raise ValueError("amount must be a finite number > 0")
            if kind == "withdrawn" and amount > self.balance:
                raise ValueError("insufficient balance")
        elif kind != "closed":
            raise ValueError(f"unknown event type: {kind!r}")
        self._events.append(event)

    def history(self) -> list[dict]:
        return list(self._events)

    def snapshot(self) -> dict:
        return {
            "owner": self.owner,
            "balance": self.balance,
            "status": self.status,
            "version": len(self._events),
        }
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import Account

OPEN = {"type": "opened", "owner": "ann"}


def opened(*more):
    acc = Account()
    acc.apply(OPEN)
    for event in more:
        acc.apply(event)
    return acc


def test_worked_example():
    acc = Account()
    acc.apply({"type": "opened", "owner": "ann"})
    acc.apply({"type": "deposited", "amount": 50})
    acc.apply({"type": "withdrawn", "amount": 20})
    assert acc.snapshot() == {"owner": "ann", "balance": 30, "status": "open", "version": 3}


def test_replay_rebuilds_from_list():
    events = [OPEN, {"type": "deposited", "amount": 10}, {"type": "deposited", "amount": 5}, {"type": "closed"}]
    acc = Account.replay(events)
    assert acc.snapshot() == {"owner": "ann", "balance": 15, "status": "closed", "version": 4}
    assert acc.history() == events


def test_fresh_account_snapshot():
    acc = Account()
    assert acc.snapshot() == {"owner": None, "balance": 0, "status": "new", "version": 0}
    assert acc.history() == []


def test_withdraw_exactly_balance_allowed_one_more_rejected():
    acc = opened({"type": "deposited", "amount": 10})
    with pytest.raises(ValueError):
        acc.apply({"type": "withdrawn", "amount": 11})
    assert acc.snapshot()["version"] == 2
    acc.apply({"type": "withdrawn", "amount": 10})
    assert acc.balance == 0
    assert acc.snapshot()["version"] == 3


def test_first_event_must_be_opened():
    acc = Account()
    with pytest.raises(ValueError):
        acc.apply({"type": "deposited", "amount": 5})
    with pytest.raises(ValueError):
        acc.apply({"type": "closed"})
    assert acc.history() == []
    assert acc.status == "new"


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


def test_no_event_accepted_after_closed():
    acc = opened({"type": "deposited", "amount": 5}, {"type": "closed"})
    assert acc.status == "closed"
    for event in ({"type": "deposited", "amount": 1}, {"type": "closed"}, {"type": "withdrawn", "amount": 1}):
        with pytest.raises(ValueError):
            acc.apply(event)
    assert acc.snapshot()["version"] == 3
    assert acc.balance == 5


def test_history_returns_a_copy():
    acc = opened({"type": "deposited", "amount": 5})
    h = acc.history()
    h.append({"type": "deposited", "amount": 100})
    h.clear()
    assert acc.snapshot()["version"] == 2
    assert acc.balance == 5
    assert acc.history() == [OPEN, {"type": "deposited", "amount": 5}]


def test_second_opened_rejected():
    acc = opened()
    with pytest.raises(ValueError):
        acc.apply({"type": "opened", "owner": "bob"})
    assert acc.owner == "ann"
    assert acc.snapshot()["version"] == 1


def test_unknown_type_rejected():
    acc = opened()
    with pytest.raises(ValueError):
        acc.apply({"type": "transferred", "amount": 1})
    assert acc.snapshot()["version"] == 1


def test_overdraft_appends_nothing():
    acc = opened({"type": "deposited", "amount": 3})
    with pytest.raises(ValueError):
        acc.apply({"type": "withdrawn", "amount": 4})
    assert acc.snapshot() == {"owner": "ann", "balance": 3, "status": "open", "version": 2}
    acc.apply({"type": "withdrawn", "amount": 1})
    assert acc.balance == 2


def test_replay_empty_list_and_invalid_sequence():
    fresh = Account.replay([])
    assert fresh.snapshot() == {"owner": None, "balance": 0, "status": "new", "version": 0}
    with pytest.raises(ValueError):
        Account.replay([{"type": "deposited", "amount": 5}])


def test_nan_and_infinite_amounts_rejected_and_not_appended():
    acc = opened({"type": "deposited", "amount": 5})
    for amount in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(ValueError):
            acc.apply({"type": "deposited", "amount": amount})
        with pytest.raises(ValueError):
            acc.apply({"type": "withdrawn", "amount": amount})
    assert acc.snapshot() == {"owner": "ann", "balance": 5, "status": "open", "version": 2}


def test_opened_without_owner_rejected_and_not_appended():
    acc = Account()
    with pytest.raises(ValueError):
        acc.apply({"type": "opened"})
    assert acc.snapshot() == {"owner": None, "balance": 0, "status": "new", "version": 0}
    acc.apply(OPEN)
    assert acc.owner == "ann"
```
