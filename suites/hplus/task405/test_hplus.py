import os

import pytest

from src.solution import run_watch, watch_once


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def test_rule01_watch_once_returns_tuple_of_dict_and_list_of_str_pairs(tmp_path):
    """Rule 1: watch_once(root: str, state: dict) -> tuple[dict, list[tuple[str, str]]]"""
    put(tmp_path / "note.md", b"n")
    result = watch_once(str(tmp_path), {})
    assert isinstance(result, tuple)
    assert len(result) == 2
    assert isinstance(result[0], dict)
    assert isinstance(result[1], list)
    assert len(result[1]) == 1
    for event in result[1]:
        assert isinstance(event, tuple)
        assert len(event) == 2
        assert isinstance(event[0], str) and isinstance(event[1], str)


def test_rule03_files_in_subdirectories_are_in_the_snapshot(tmp_path):
    """Rule 3: recursive"""
    put(tmp_path / "top.cfg", b"t")
    put(tmp_path / "pkg" / "mod.py", b"m")
    put(tmp_path / "pkg" / "data" / "raw" / "x.bin", b"x")
    state, events = watch_once(str(tmp_path), {})
    assert len(state) == 3
    assert len(events) == 3


def test_rule06_nested_path_uses_forward_slashes(tmp_path):
    """Rule 6: with '/' separators"""
    put(tmp_path / "docs" / "api" / "index.md", b"i")
    state, events = watch_once(str(tmp_path), {})
    assert set(state) == {"docs/api/index.md"}
    assert events == [("created", "docs/api/index.md")]


def test_rule07_snapshot_value_is_size_and_mtime_ns_of_os_stat(tmp_path):
    """Rule 7: to the tuple (size, mtime_ns) from os.stat"""
    put(tmp_path / "data.bin", b"12345")
    put(tmp_path / "empty.bin", b"")
    os.utime(tmp_path / "data.bin", ns=(1_600_000_000_123_456_789, 1_600_000_000_000_000_000))
    state, _ = watch_once(str(tmp_path), {})
    for name, size in (("data.bin", 5), ("empty.bin", 0)):
        st = os.stat(tmp_path / name)
        assert st.st_size == size
        assert state[name] == (st.st_size, st.st_mtime_ns)


def test_rule10_removed_file_gives_deleted_event(tmp_path):
    """Rule 10: ('deleted', path) for paths only in the old one"""
    put(tmp_path / "old.log", b"o")
    put(tmp_path / "stay.log", b"s")
    state, _ = watch_once(str(tmp_path), {})
    os.remove(tmp_path / "old.log")
    _, events = watch_once(str(tmp_path), state)
    assert events == [("deleted", "old.log")]
    empty = tmp_path / "empty_dir"
    empty.mkdir()
    _, events = watch_once(str(empty), {"ghost.txt": (4, 1_600_000_000_000_000_000)})
    assert events == [("deleted", "ghost.txt")]


def test_rule12_events_of_mixed_kinds_are_sorted_by_path(tmp_path):
    """Rule 12: sorted by path"""
    put(tmp_path / "a_changed", b"1")
    put(tmp_path / "b_removed", b"1")
    state, _ = watch_once(str(tmp_path), {})
    put(tmp_path / "a_changed", b"333")
    os.remove(tmp_path / "b_removed")
    put(tmp_path / "c_added", b"1")
    _, events = watch_once(str(tmp_path), state)
    assert events == [("modified", "a_changed"), ("deleted", "b_removed"), ("created", "c_added")]
    other = tmp_path / "many"
    names = ["delta", "alpha", "hotel", "charlie", "golf", "bravo", "foxtrot", "echo"]
    for name in names:
        put(other / name, b"1")
    _, events = watch_once(str(other), {})
    assert events == [("created", name) for name in sorted(names)]


def test_rule14_missing_root_raises_file_not_found_error(tmp_path):
    """Rule 14: A missing root raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        watch_once(str(tmp_path / "absent" / "deeper"), {})
    gone = tmp_path / "gone"
    put(gone / "f.txt", b"f")
    state, _ = watch_once(str(gone), {})
    os.remove(gone / "f.txt")
    os.rmdir(gone)
    with pytest.raises(FileNotFoundError):
        watch_once(str(gone), state)
    with pytest.raises(FileNotFoundError):
        run_watch(str(tmp_path / "never_made"), 2, lambda: None, lambda kind, path: None)


def test_rule18_snapshot_is_taken_after_the_call_of_sleep(tmp_path):
    """Rule 18: call sleep(), take a new snapshot"""
    seen = []

    def sleep_once():
        put(tmp_path / "late.txt", b"l")

    assert run_watch(str(tmp_path), 1, sleep_once, lambda kind, path: seen.append((kind, path))) == 1
    assert seen == [("created", "late.txt")]

    other = tmp_path / "other"
    other.mkdir()
    calls = []
    seen_other = []

    def sleep_third():
        calls.append(1)
        if len(calls) == 3:
            put(other / "third.txt", b"3")

    assert run_watch(str(other), 3, sleep_third, lambda kind, path: seen_other.append((kind, path))) == 1
    assert seen_other == [("created", "third.txt")]


def test_rule21_on_event_is_called_in_the_order_of_the_events(tmp_path):
    """Rule 21: in order"""
    put(tmp_path / "p", b"1")
    put(tmp_path / "q", b"1")
    log = []
    calls = []

    def sleep():
        calls.append(1)
        if len(calls) == 1:
            os.remove(tmp_path / "p")
            put(tmp_path / "q", b"4444")
            put(tmp_path / "r", b"1")
            put(tmp_path / "a0", b"1")

    run_watch(str(tmp_path), 1, sleep, lambda kind, path: log.append((kind, path)))
    assert log == [("created", "a0"), ("deleted", "p"), ("modified", "q"), ("created", "r")]


def test_rule23_iterations_that_is_not_an_int_raises_value_error(tmp_path):
    """Rule 23: iterations must be an int [...] ValueError)"""
    for bad in (2.5, "3", None, [1]):
        with pytest.raises(ValueError):
            run_watch(str(tmp_path), bad, lambda: None, lambda kind, path: None)


def test_rule24_negative_iterations_raises_value_error(tmp_path):
    """Rule 24: >= 0"""
    for bad in (-5, -100):
        with pytest.raises(ValueError):
            run_watch(str(tmp_path), bad, lambda: None, lambda kind, path: None)


def test_rule25_bool_iterations_raises_value_error(tmp_path):
    """Rule 25: (bool excluded"""
    for bad in (False, True):
        with pytest.raises(ValueError):
            run_watch(str(tmp_path), bad, lambda: None, lambda kind, path: None)
