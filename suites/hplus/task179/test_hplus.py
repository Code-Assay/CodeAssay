import sys
import threading
import time

import pytest

from src.solution import Bank


def test_rule03_transfer_that_succeeds_moves_the_amount():
    """Rule 3: moves amount units from account src to account dst [...] otherwise it debits src, credits dst"""
    bank = Bank({"x": 40, "y": 7, "z": 3})
    bank.transfer("x", "y", 15)
    assert bank.balance("x") == 25
    assert bank.balance("y") == 22
    bank.transfer("y", "z", 22)
    assert bank.balance("y") == 0
    assert bank.balance("z") == 25


def test_rule04_transfer_with_unknown_account_raises_key_error():
    """Rule 4: it raises KeyError if either account is unknown"""
    bank = Bank({"p": 5, "q": 5})
    with pytest.raises(KeyError):
        bank.transfer("p", "nobody", 1)
    with pytest.raises(KeyError):
        bank.transfer("nobody", "q", 1)


def test_rule09_transfer_that_succeeds_returns_true():
    """Rule 9: and returns True"""
    bank = Bank({"x": 40, "y": 7})
    assert bank.transfer("x", "y", 15) is True
    assert bank.transfer("y", "x", 22) is True


def test_rule10_transfers_around_three_accounts_finish():
    """Rule 10: Concurrent transfers among any accounts must never deadlock (acquire the two account locks in a fixed global order regardless of transfer direction)"""
    old_interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        bank = Bank({"north": 500_000, "south": 500_000, "east": 500_000})
        routes = [
            ("north", "south"),
            ("south", "east"),
            ("east", "north"),
            ("south", "north"),
            ("east", "south"),
            ("north", "east"),
        ]
        start = threading.Barrier(len(routes))

        def worker(src, dst):
            start.wait()
            for _ in range(3000):
                bank.transfer(src, dst, 1)

        # Daemon threads and one shared limit, so that the test ends when a program
        # deadlocks. The work takes a fraction of a second when no thread is stuck.
        threads = [
            threading.Thread(target=worker, args=route, daemon=True) for route in routes
        ]
        for t in threads:
            t.start()
        limit = time.monotonic() + 60
        for t in threads:
            t.join(timeout=max(0.0, limit - time.monotonic()))
        assert all(not t.is_alive() for t in threads)
    finally:
        sys.setswitchinterval(old_interval)


def test_rule12_balance_is_an_int():
    """Rule 12: balance(account) -> int"""
    bank = Bank({"x": 40, "y": 7})
    assert isinstance(bank.balance("x"), int)
    bank.transfer("x", "y", 15)
    assert isinstance(bank.balance("y"), int)


def test_rule14_balance_of_unknown_account_raises_key_error():
    """Rule 14: (KeyError if unknown)"""
    bank = Bank({"p": 5, "q": 5})
    with pytest.raises(KeyError):
        bank.balance("nobody")


def test_rule15_total_is_an_int():
    """Rule 15: total() -> int"""
    bank = Bank({"x": 40, "y": 7})
    assert isinstance(bank.total(), int)
    bank.transfer("x", "y", 15)
    assert isinstance(bank.total(), int)


def test_rule16_total_is_the_sum_of_all_balances():
    """Rule 16: returns the summed balance of all accounts"""
    bank = Bank({"x": 40, "y": 7, "z": 3})
    assert bank.total() == 50
    bank.transfer("x", "z", 10)
    assert bank.total() == 50
    assert Bank({"only": 9}).total() == 9


def test_rule17_worked_example():
    """Rule 17: Example: bank = Bank({'a': 100, 'b': 0}); bank.transfer('a', 'b', 30) returns True with balance('a')==70 and balance('b')==30; bank.transfer('a', 'b', 1000) returns False and leaves balances unchanged; bank.transfer('a', 'a', 5) raises ValueError; total() stays 100 throughout"""
    bank = Bank({'a': 100, 'b': 0})
    assert bank.total() == 100
    assert bank.transfer('a', 'b', 30) is True
    assert bank.balance('a') == 70
    assert bank.balance('b') == 30
    assert bank.total() == 100
    assert bank.transfer('a', 'b', 1000) is False
    assert bank.balance('a') == 70
    assert bank.balance('b') == 30
    assert bank.total() == 100
    with pytest.raises(ValueError):
        bank.transfer('a', 'a', 5)
    assert bank.total() == 100
