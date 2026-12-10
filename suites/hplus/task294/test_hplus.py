import bisect
import hashlib

import pytest

from src.solution import HashRing


def test_rule03_keys_with_the_same_first_four_bytes_get_the_same_node():
    """Rule 3: is the first 4 bytes of hashlib.sha256"""
    # the description states that 'n98307#0' and 'n102588#0' hash to the same point,
    # so as keys they have one position and one owner on any ring
    for present in ("n102588", "n98307"):
        ring = HashRing(1)
        for name in (present, "oak", "pine", "elm"):
            ring.add_node(name)
        assert ring.get_node("n98307#0") == ring.get_node("n102588#0")


def test_rule04_names_and_keys_outside_ascii_are_hashed_as_utf8():
    """Rule 4: of the UTF-8 encoding of f'{n}#{i}'"""

    def point(text):
        return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "big")

    names = ["zürich", "kraków", "東京"]
    ring = HashRing(5)
    owner = {}
    for name in names:
        ring.add_node(name)
        for i in range(5):
            owner.setdefault(point(f"{name}#{i}"), name)
    points = sorted(owner)
    for n in range(60):
        key = f"clé-{n}"
        idx = bisect.bisect_left(points, point(key))
        expected = owner[points[idx if idx < len(points) else 0]]
        assert ring.get_node(key) == expected


def test_rule06_key_that_is_not_a_str_is_hashed_from_its_str():
    """Rule 6: a key is hashed the same way from its str()"""
    ring = HashRing(8)
    for name in ("red", "green", "blue"):
        ring.add_node(name)
    for key in (7, 1234567, 2.5, (1, 2)):
        assert ring.get_node(key) == ring.get_node(str(key))


def test_rule13_key_at_the_position_of_a_point_gets_the_owner_of_that_point():
    """Rule 13: at or after the key's position"""
    ring = HashRing(1)
    ring.add_node("east")
    ring.add_node("west")
    assert ring.get_node("east#0") == "east"
    assert ring.get_node("west#0") == "west"
    wide = HashRing(3)
    for name in ("north", "south", "centre"):
        wide.add_node(name)
    for name in ("north", "south", "centre"):
        for i in range(3):
            assert wide.get_node(f"{name}#{i}") == name


def test_rule15_lookup_on_an_empty_ring_returns_none():
    """Rule 15: or None when the ring is empty"""
    ring = HashRing(4)
    assert ring.get_node("user:17") is None
    assert ring.get_node("order/9") is None
    ring.add_node("left")
    ring.add_node("right")
    ring.remove_node("right")
    ring.remove_node("left")
    assert ring.get_node("user:17") is None


def test_rule17_node_names_come_back_sorted():
    """Rule 17: nodes() -> sorted"""
    ring = HashRing(2)
    for name in ("delta", "alpha", "charlie", "bravo"):
        ring.add_node(name)
    assert list(ring.nodes()) == ["alpha", "bravo", "charlie", "delta"]
    ring.remove_node("alpha")
    ring.add_node("able")
    assert list(ring.nodes()) == ["able", "bravo", "charlie", "delta"]


def test_rule18_replicas_that_is_not_an_int_raises_value_error():
    """Rule 18: replicas must be an int [...] else ValueError"""
    for bad in (2.5, 3.0, "3", None):
        with pytest.raises(ValueError):
            HashRing(bad)


def test_rule19_replicas_true_raises_value_error():
    """Rule 19: (bool excluded)"""
    with pytest.raises(ValueError):
        HashRing(True)
    with pytest.raises(ValueError):
        HashRing(replicas=True)


def test_rule20_replicas_below_one_raises_value_error():
    """Rule 20: replicas must be [...] >= 1 [...] else ValueError"""
    for bad in (0, -3, -100):
        with pytest.raises(ValueError):
            HashRing(bad)


def test_rule24_earlier_added_node_keeps_a_shared_point():
    """Rule 24: when two nodes collide on a point the later added node loses (the earlier node keeps the point)"""
    # with one replica each, the two nodes have only the point they share
    for earlier, later in (("n102588", "n98307"), ("n98307", "n102588")):
        ring = HashRing(1)
        ring.add_node(earlier)
        ring.add_node(later)
        for key in ("apple", "pear", "user:42"):
            assert ring.get_node(key) == earlier


def test_rule26_shared_point_passes_to_the_next_node_in_add_order():
    """Rule 26: in add order"""
    a, b, c = "n263386", "n936696", "n1776957"
    assert len({hashlib.sha256(f"{n}#0".encode("utf-8")).digest()[:4] for n in (a, b, c)}) == 1
    ring = HashRing(1)
    for name in (a, b, c):
        ring.add_node(name)
    ring.remove_node(a)
    assert ring.get_node("apple") == b
    other = HashRing(1)
    for name in (c, a, b):
        other.add_node(name)
    other.remove_node(c)
    assert other.get_node("apple") == a
