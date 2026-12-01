import bisect
import hashlib

import pytest

from src.solution import HashRing


def point(text):
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:4], "big")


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


def test_empty_ring_returns_none_and_nodes_sorted():
    r = HashRing()
    assert r.get_node("x") is None
    for node in ("c", "a", "b"):
        r.add_node(node)
    assert r.nodes() == ["a", "b", "c"]


def test_invalid_replicas_and_node_names():
    for bad in (0, -1, True, 2.0):
        with pytest.raises(ValueError):
            HashRing(bad)
    r = HashRing()
    for bad in ("", 5, None):
        with pytest.raises(ValueError):
            r.add_node(bad)


def test_distribution_is_balanced():
    r = HashRing(replicas=100)
    for i in range(10):
        r.add_node(f"n{i}")
    counts = {}
    for i in range(10_000):
        counts[r.get_node(f"key-{i}")] = counts.get(r.get_node(f"key-{i}"), 0) + 1
    assert len(counts) == 10
    assert max(counts.values()) <= 2500


def test_get_node_after_removing_every_node():
    r = HashRing(replicas=2)
    r.add_node("a")
    r.remove_node("a")
    assert r.get_node("k") is None
    assert r.nodes() == []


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
