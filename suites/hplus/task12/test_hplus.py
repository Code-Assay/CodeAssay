import hashlib
import itertools

from src.solution import dir_hash


def _make_tree(root, files):
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content)


def _digest_with_decimal_lengths(files, order):
    h = hashlib.sha256()
    for rel in order:
        path_bytes = rel.encode("utf-8")
        h.update(str(len(path_bytes)).encode("ascii") + b":" + path_bytes)
        h.update(str(len(files[rel])).encode("ascii") + b":" + files[rel])
    return h.hexdigest()


def test_rule02_file_in_nested_directories_is_part_of_the_hash(tmp_path):
    """Rule 2: Recursively collect every regular file under path"""
    _make_tree(tmp_path, {"top.bin": b"t", "lvl1/lvl2/lvl3/deep.bin": b"old"})
    before = dir_hash(str(tmp_path))
    (tmp_path / "lvl1" / "lvl2" / "lvl3" / "deep.bin").write_bytes(b"newer content")
    changed = dir_hash(str(tmp_path))
    assert changed != before
    _make_tree(tmp_path, {"lvl1/lvl2/added.bin": b"more"})
    assert dir_hash(str(tmp_path)) != changed


def test_rule03_empty_directories_do_not_change_the_hash(tmp_path):
    """Rule 3: ignore directories themselves"""
    _make_tree(tmp_path, {"a.txt": b"one", "pkg/b.txt": b"two"})
    before = dir_hash(str(tmp_path))
    (tmp_path / "empty").mkdir()
    (tmp_path / "pkg" / "inner" / "void").mkdir(parents=True)
    assert dir_hash(str(tmp_path)) == before


def test_rule04_files_are_fed_in_order_of_relative_posix_path(tmp_path):
    """Rule 4: sort the files by their relative POSIX path"""
    trees = [
        ({"gamma": b"3", "alpha": b"1", "beta": b"22"}, ["alpha", "beta", "gamma"]),
        (
            {"m.txt": b"mm", "z/a.txt": b"za", "b.txt": b"b", "c/y.txt": b"yy", "c/d.txt": b"cd"},
            ["b.txt", "c/d.txt", "c/y.txt", "m.txt", "z/a.txt"],
        ),
    ]
    for number, (files, order) in enumerate(trees):
        root = tmp_path / f"tree{number}"
        _make_tree(root, files)
        # The description does not say in which form a byte length is fed, so no
        # exact digest is asserted. The digest must not be one that the stated
        # steps give, with the lengths as decimal digits, for another order of
        # the files than the sorted one.
        wrong_orders = [other for other in itertools.permutations(order) if list(other) != order]
        assert dir_hash(str(root)) not in {_digest_with_decimal_lengths(files, other) for other in wrong_orders}


def test_rule05_equal_trees_in_different_places_have_the_same_hash(tmp_path):
    """Rule 5: (relative to path)"""
    files = {"r.txt": b"root", "d/e.txt": b"nested"}
    left = tmp_path / "left"
    right = tmp_path / "some" / "other" / "place"
    _make_tree(left, files)
    _make_tree(right, files)
    assert dir_hash(str(left)) == dir_hash(str(right))


def test_rule06_path_length_keeps_a_longer_name_apart_from_shifted_content(tmp_path):
    """Rule 6: the byte length of the UTF-8 relative path followed by a colon"""
    one = tmp_path / "one"
    two = tmp_path / "two"
    # Without the length of the path both trees would feed a13:xyzb7:1234567.
    _make_tree(one, {"a": b"xyzb7:1234567"})
    _make_tree(two, {"a1": b"xyz", "b": b"1234567"})
    assert dir_hash(str(one)) != dir_hash(str(two))


def test_rule08_content_length_keeps_content_apart_from_a_following_file(tmp_path):
    """Rule 8: then the byte length of the file content followed by a colon"""
    one = tmp_path / "one"
    two = tmp_path / "two"
    # Without the length of the content both trees would feed 1:ax1:by.
    _make_tree(one, {"a": b"x1:by"})
    _make_tree(two, {"a": b"x", "b": b"y"})
    assert dir_hash(str(one)) != dir_hash(str(two))


def test_rule09_content_change_of_the_same_length_changes_the_hash(tmp_path):
    """Rule 9: then the content bytes"""
    _make_tree(tmp_path, {"data.bin": b"abcdef", "sub/k": b"\x00\x01"})
    first = dir_hash(str(tmp_path))
    (tmp_path / "data.bin").write_bytes(b"abcdeg")
    second = dir_hash(str(tmp_path))
    assert second != first
    (tmp_path / "sub" / "k").write_bytes(b"\x01\x00")
    assert dir_hash(str(tmp_path)) != second
