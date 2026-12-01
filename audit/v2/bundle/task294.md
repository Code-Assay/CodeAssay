# task294: Consistent Hash Ring

## Description

Implement class HashRing(replicas: int = 100) that places each node at replicas virtual points on a ring of 2**32 positions. The point for node n and replica index i (0 .. replicas-1) is the first 4 bytes of hashlib.sha256 of the UTF-8 encoding of f'{n}#{i}' read as a big-endian integer; a key is hashed the same way from its str() without any suffix. add_node(node: str) adds the node and raises ValueError when it is already present; remove_node(node) removes it and raises KeyError when absent; get_node(key) -> str | None returns the node that owns the first ring point at or after the key's position, wrapping around to the smallest point, or None when the ring is empty; nodes() -> sorted list of node names; replicas must be an int >= 1 (bool excluded) else ValueError; node names must be non-empty str else ValueError, checked in add_node and remove_node before anything else, so remove_node('') raises ValueError rather than KeyError. Lookups use bisect on a sorted list of points and never scan every point; when two nodes collide on a point the later added node loses (the earlier node keeps the point). Tests check that removing one of ten nodes moves only keys that belonged to it and that 10,000 keys over ten nodes with 100 replicas leave no node with more than 25 percent of the keys. Example: r = HashRing(); r.add_node('a'); r.get_node('any key') == 'a'; r.add_node('b'); r.remove_node('a'); r.get_node('any key') == 'b'.

## Reference solution (src/solution.py)

```python
import bisect
import hashlib


def _point(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "big")


class HashRing:
    """Consistent hashing with virtual nodes on a 2**32 ring."""

    def __init__(self, replicas: int = 100) -> None:
        if isinstance(replicas, bool) or not isinstance(replicas, int) or replicas < 1:
            raise ValueError("replicas must be an int >= 1")
        self._replicas = replicas
        self._points: list = []       # sorted ring positions
        self._owner: dict = {}        # position -> node
        self._nodes: set = set()

    @staticmethod
    def _check_node(node) -> None:
        if not isinstance(node, str) or not node:
            raise ValueError("node must be a non-empty str")

    def add_node(self, node: str) -> None:
        self._check_node(node)
        if node in self._nodes:
            raise ValueError(f"node {node!r} already present")
        self._nodes.add(node)
        for i in range(self._replicas):
            pos = _point(f"{node}#{i}")
            if pos in self._owner:
                continue
            self._owner[pos] = node
            bisect.insort(self._points, pos)

    def remove_node(self, node: str) -> None:
        self._check_node(node)
        if node not in self._nodes:
            raise KeyError(node)
        self._nodes.discard(node)
        for i in range(self._replicas):
            pos = _point(f"{node}#{i}")
            if self._owner.get(pos) == node:
                del self._owner[pos]
                idx = bisect.bisect_left(self._points, pos)
                del self._points[idx]

    def get_node(self, key):
        if not self._points:
            return None
        pos = _point(str(key))
        idx = bisect.bisect_left(self._points, pos)
        if idx == len(self._points):
            idx = 0
        return self._owner[self._points[idx]]

    def nodes(self) -> list:
        return sorted(self._nodes)
```

## Full test suite (tests/test_solution.py)

```python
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
```
