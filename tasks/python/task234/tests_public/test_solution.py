import pytest

from src.solution import issue_key, revoke, verify_key

KEY = "svc_AAECAwQFBgcICQoLDA0ODxAREhMUFRYX"
HASH = "001ffc6dad11886fe9a95e2e75397d0f3096610c23f0c93874ab173f3b699b4e"


def seq_rng(n):
    return bytes(range(n))


def const_rng(value):
    return lambda n: bytes([value]) * n


def test_issued_key_verifies_against_its_record():
    key, record = issue_key("ab", const_rng(255))
    assert key == "ab_" + "_" * 32
    assert verify_key(key, [record]) is True


def test_invalid_prefix_raises_value_error():
    for bad in ("a", "abcdefghijk", "ABC", "sv1", "sv-c", ""):
        with pytest.raises(ValueError):
            issue_key(bad, seq_rng)
    assert issue_key("abcdefghij", seq_rng)[1]["prefix"] == "abcdefghij"


def test_non_str_prefix_raises_type_error():
    with pytest.raises(TypeError):
        issue_key(b"svc", seq_rng)


def test_key_without_underscore_returns_false():
    key, record = issue_key("svc", seq_rng)
    assert verify_key(key.replace("_", "-"), [record]) is False
    assert verify_key("", [record]) is False


def test_revoke_wrong_key_leaves_list_unchanged():
    k1, r1 = issue_key("svc", seq_rng)
    records = [r1]
    assert revoke(records, k1[:-1] + "Q") is False
    assert revoke(records, "nounderscore") is False
    assert records == [r1]
