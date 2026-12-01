import bisect
import hashlib

import pytest

from src.solution import HashRing


def point(text):
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:4], "big")


def test_worked_example():
    r = HashRing()
    r.add_node("a")
    assert r.get_node("any key") == "a"
    r.add_node("b")
    r.remove_node("a")
    assert r.get_node("any key") == "b"


def test_duplicate_add_and_missing_remove_raise():
    r = HashRing()
    r.add_node("a")
    with pytest.raises(ValueError):
        r.add_node("a")
    with pytest.raises(KeyError):
        r.remove_node("zzz")


def test_wraparound_past_the_largest_point():
    r = HashRing(replicas=1)
    r.add_node("solo")
    assert r.get_node("anything") == "solo"
    r.add_node("other")
    keys = [f"k{i}" for i in range(200)]
    assert {r.get_node(k) for k in keys} == {"solo", "other"}


def test_removing_a_node_moves_only_its_keys():
    r = HashRing()
    nodes = [f"node{i}" for i in range(10)]
    for n in nodes:
        r.add_node(n)
    keys = [f"key{i}" for i in range(5000)]
    before = {k: r.get_node(k) for k in keys}
    r.remove_node("node3")
    after = {k: r.get_node(k) for k in keys}
    assert all(after[k] != "node3" for k in keys)
    for k in keys:
        if before[k] != "node3":
            assert after[k] == before[k]
    assert sum(1 for k in keys if before[k] == "node3") > 0


def test_remove_then_readd_restores_mapping():
    r = HashRing(replicas=20)
    for n in ("a", "b", "c"):
        r.add_node(n)
    keys = [f"k{i}" for i in range(300)]
    before = [r.get_node(k) for k in keys]
    r.remove_node("b")
    r.add_node("b")
    assert [r.get_node(k) for k in keys] == before


def test_key_hash_has_no_replica_suffix():
    r = HashRing(replicas=1)
    r.add_node("x")
    r.add_node("y")
    keys = [f"key{i}" for i in range(50)]
    pts = sorted((point(f"{n}#0"), n) for n in ("x", "y"))
    for k in keys:
        idx = bisect.bisect_left([p for p, _ in pts], point(k))
        assert r.get_node(k) == pts[idx % 2][1]


def test_remove_node_validates_the_name_before_looking_it_up():
    r = HashRing(3)
    r.add_node("a")
    for bad in ("", None, 3):
        with pytest.raises(ValueError):
            r.remove_node(bad)
    assert r.nodes() == ["a"]


def test_removing_a_non_owner_claimant_leaves_the_owner_in_place():
    first, second = "n98307", "n102588"
    r = HashRing(1)
    r.add_node(first)
    r.add_node(second)
    r.remove_node(second)
    assert r.get_node("k") == first and r.nodes() == [first]
    r.add_node(second)
    r.remove_node(first)
    assert r.get_node("k") == second and r.nodes() == [second]
