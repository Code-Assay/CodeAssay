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


def test_lookup_matches_manual_bisect():
    r = HashRing(replicas=3)
    for node in ("n1", "n2"):
        r.add_node(node)
    points = sorted((point(f"{n}#{i}"), n) for n in ("n1", "n2") for i in range(3))
    for key in ("k1", "k2", "k3", 42):
        pos = point(str(key))
        idx = bisect.bisect_left([p for p, _ in points], pos)
        expected = points[idx % len(points)][1]
        assert r.get_node(key) == expected


def test_duplicate_add_and_missing_remove_raise():
    r = HashRing()
    r.add_node("a")
    with pytest.raises(ValueError):
        r.add_node("a")
    with pytest.raises(KeyError):
        r.remove_node("zzz")


def test_empty_ring_returns_none_and_nodes_sorted():
    r = HashRing()
    assert r.get_node("x") is None
    for node in ("c", "a", "b"):
        r.add_node(node)
    assert r.nodes() == ["a", "b", "c"]


def test_wraparound_past_the_largest_point():
    r = HashRing(replicas=1)
    r.add_node("solo")
    assert r.get_node("anything") == "solo"
    r.add_node("other")
    keys = [f"k{i}" for i in range(200)]
    assert {r.get_node(k) for k in keys} == {"solo", "other"}


def test_invalid_replicas_and_node_names():
    for bad in (0, -1, True, 2.0):
        with pytest.raises(ValueError):
            HashRing(bad)
    r = HashRing()
    for bad in ("", 5, None):
        with pytest.raises(ValueError):
            r.add_node(bad)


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


def test_distribution_is_balanced():
    r = HashRing(replicas=100)
    for i in range(10):
        r.add_node(f"n{i}")
    counts = {}
    for i in range(10_000):
        counts[r.get_node(f"key-{i}")] = counts.get(r.get_node(f"key-{i}"), 0) + 1
    assert len(counts) == 10
    assert max(counts.values()) <= 2500


def test_remove_then_readd_restores_mapping():
    r = HashRing(replicas=20)
    for n in ("a", "b", "c"):
        r.add_node(n)
    keys = [f"k{i}" for i in range(300)]
    before = [r.get_node(k) for k in keys]
    r.remove_node("b")
    r.add_node("b")
    assert [r.get_node(k) for k in keys] == before


def test_get_node_after_removing_every_node():
    r = HashRing(replicas=2)
    r.add_node("a")
    r.remove_node("a")
    assert r.get_node("k") is None
    assert r.nodes() == []


def test_key_hash_has_no_replica_suffix():
    r = HashRing(replicas=1)
    r.add_node("x")
    r.add_node("y")
    keys = [f"key{i}" for i in range(50)]
    pts = sorted((point(f"{n}#0"), n) for n in ("x", "y"))
    for k in keys:
        idx = bisect.bisect_left([p for p, _ in pts], point(k))
        assert r.get_node(k) == pts[idx % 2][1]


def test_ownership_matches_a_hand_computed_ring_with_the_default_replicas():
    def point(text):
        return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "big")

    nodes = ["alpha", "beta", "delta"]
    ring = HashRing()
    owner = {}
    for node in nodes:
        ring.add_node(node)
        for i in range(100):
            owner.setdefault(point(f"{node}#{i}"), node)
    points = sorted(owner)
    for n in range(3000):
        key = f"key-{n}"
        idx = bisect.bisect_left(points, point(key))
        expected = owner[points[idx if idx < len(points) else 0]]
        assert ring.get_node(key) == expected


def test_remove_node_validates_the_name_before_looking_it_up():
    r = HashRing(3)
    r.add_node("a")
    for bad in ("", None, 3):
        with pytest.raises(ValueError):
            r.remove_node(bad)
    assert r.nodes() == ["a"]


def test_colliding_point_passes_to_the_later_node_when_the_owner_is_removed():
    first, second = "n98307", "n102588"
    assert hashlib.sha256(f"{first}#0".encode()).digest()[:4] == hashlib.sha256(f"{second}#0".encode()).digest()[:4]
    r = HashRing(1)
    r.add_node(first)
    r.add_node(second)
    assert r.get_node("k") == first
    r.remove_node(first)
    assert r.nodes() == [second]
    assert r.get_node("k") == second
    r.remove_node(second)
    assert r.get_node("k") is None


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
