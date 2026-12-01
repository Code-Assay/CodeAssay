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
