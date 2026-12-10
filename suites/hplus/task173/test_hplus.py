import sqlite3

import pytest

from src.solution import transfer


def _open_wallets(target=":memory:"):
    conn = sqlite3.connect(target)
    conn.execute("CREATE TABLE wallets (owner_id INTEGER PRIMARY KEY, coins INTEGER)")
    conn.executemany(
        "INSERT INTO wallets (owner_id, coins) VALUES (?, ?)",
        [(10, 40), (20, 5), (30, 7)],
    )
    conn.commit()
    return conn


def _coins(conn):
    return dict(conn.execute("SELECT owner_id, coins FROM wallets").fetchall())


def test_rule02_amount_is_moved_between_the_two_rows():
    """Rule 2: moves `amount` from the row whose id_column == from_id to the row whose id_column == to_id"""
    conn = _open_wallets()
    transfer(conn, "wallets", "owner_id", "coins", 10, 20, 25)
    stored = _coins(conn)
    assert stored[10] == 15
    assert stored[20] == 30
    transfer(conn, "wallets", "owner_id", "coins", 20, 30, 10)
    stored = _coins(conn)
    assert stored[20] == 20
    assert stored[30] == 17
    conn.close()


def test_rule06_bool_amount_is_rejected():
    """Rule 6: (not bool)"""
    conn = _open_wallets()
    with pytest.raises(ValueError):
        transfer(conn, "wallets", "owner_id", "coins", 10, 20, True)
    conn.close()


def test_rule08_same_source_and_destination_is_rejected():
    """Rule 8: from_id and to_id must differ else ValueError"""
    conn = _open_wallets()
    with pytest.raises(ValueError):
        transfer(conn, "wallets", "owner_id", "coins", 10, 10, 5)
    with pytest.raises(ValueError):
        transfer(conn, "wallets", "owner_id", "coins", 30, 30, 1)
    conn.close()


def test_rule13_failure_of_the_second_write_leaves_balances_unchanged():
    """Rule 13: On ANY failure after starting, the transaction is rolled back so balances are unchanged"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE vault (slot INTEGER PRIMARY KEY, gold INTEGER CHECK (gold <= 100))")
    conn.executemany("INSERT INTO vault (slot, gold) VALUES (?, ?)", [(7, 60), (8, 90)])
    conn.commit()
    try:
        # the credit would give 110, which the CHECK constraint of the column refuses
        transfer(conn, "vault", "slot", "gold", 7, 8, 20)
    except Exception:
        pass
    assert dict(conn.execute("SELECT slot, gold FROM vault").fetchall()) == {7: 60, 8: 90}
    conn.close()


def test_rule14_successful_transfer_is_committed(tmp_path):
    """Rule 14: on success it is committed"""
    conn = _open_wallets()
    transfer(conn, "wallets", "owner_id", "coins", 10, 20, 15)
    conn.rollback()
    stored = _coins(conn)
    assert stored[10] == 25
    assert stored[20] == 20
    conn.close()

    path = str(tmp_path / "wallets.db")
    conn = _open_wallets(path)
    transfer(conn, "wallets", "owner_id", "coins", 30, 10, 4)
    other = sqlite3.connect(path)
    try:
        seen = _coins(other)
    finally:
        other.close()
    conn.close()
    assert seen[30] == 3
    assert seen[10] == 44
