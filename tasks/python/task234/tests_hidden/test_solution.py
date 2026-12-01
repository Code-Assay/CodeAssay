import pytest

from src.solution import issue_key, revoke, verify_key

KEY = "svc_AAECAwQFBgcICQoLDA0ODxAREhMUFRYX"
HASH = "001ffc6dad11886fe9a95e2e75397d0f3096610c23f0c93874ab173f3b699b4e"


def seq_rng(n):
    return bytes(range(n))


def const_rng(value):
    return lambda n: bytes([value]) * n


def test_example_from_description():
    key, record = issue_key("svc", seq_rng)
    assert key == KEY
    assert record == {"prefix": "svc", "lookup": "AAECAwQF", "hash": HASH}


def test_record_never_stores_plain_key():
    calls = []

    def rng(n):
        calls.append(n)
        return seq_rng(n)

    key, record = issue_key("svc", rng)
    assert calls == [24]
    assert set(record) == {"prefix", "lookup", "hash"}
    secret_part = key.split("_", 1)[1]
    assert secret_part not in record.values()
    assert secret_part[8:] not in str(record)
    assert len(record["hash"]) == 64


def test_tampered_key_is_rejected():
    key, record = issue_key("svc", seq_rng)
    last = key[-1]
    assert verify_key(key[:-1] + ("A" if last != "A" else "B"), [record]) is False
    assert verify_key("svd" + key[3:], [record]) is False
    assert verify_key(key[:4] + "B" + key[5:], [record]) is False
    assert verify_key(key, [record]) is True


def test_verify_searches_among_many_records():
    records = []
    keys = []
    for v in range(5):
        k, r = issue_key("api", const_rng(v))
        keys.append(k)
        records.append(r)
    assert all(verify_key(k, records) for k in keys)
    assert verify_key(keys[2], records[:2] + records[3:]) is False
    assert verify_key(keys[2], []) is False


def test_revoke_removes_only_matching_record():
    k1, r1 = issue_key("svc", const_rng(1))
    k2, r2 = issue_key("svc", const_rng(2))
    records = [r1, r2]
    assert revoke(records, k1) is True
    assert records == [r2]
    assert verify_key(k1, records) is False
    assert verify_key(k2, records) is True
    assert revoke(records, k1) is False
    assert records == [r2]


def test_prefix_with_trailing_newline_is_rejected():
    with pytest.raises(ValueError):
        issue_key("svc\n", lambda n: bytes(range(n)))
    with pytest.raises(ValueError):
        issue_key("s\nvc", lambda n: bytes(range(n)))
