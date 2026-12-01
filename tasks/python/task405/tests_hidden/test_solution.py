import os

import pytest

from src.solution import run_watch, watch_once


def touch(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_worked_example(tmp_path):
    touch(tmp_path / "a.txt", "a")
    seen = []
    calls = []

    def sleep():
        calls.append(1)
        if len(calls) == 1:
            touch(tmp_path / "b.txt", "b")

    assert run_watch(str(tmp_path), 2, sleep, lambda k, p: seen.append((k, p))) == 1
    assert seen == [("created", "b.txt")]
    assert len(calls) == 2


def test_state_is_not_modified(tmp_path):
    touch(tmp_path / "x", "1")
    state = {}
    watch_once(str(tmp_path), state)
    assert state == {}


def test_modification_detected_by_mtime_with_same_size(tmp_path):
    f = tmp_path / "same"
    touch(f, "abc")
    state, _ = watch_once(str(tmp_path), {})
    os.utime(f, ns=(state["same"][1] + 1_000_000_000, state["same"][1] + 1_000_000_000))
    _, events = watch_once(str(tmp_path), state)
    assert events == [("modified", "same")]


def test_symlinks_are_ignored(tmp_path):
    touch(tmp_path / "real", "r")
    os.symlink(tmp_path / "real", tmp_path / "link")
    (tmp_path / "d").mkdir()
    os.symlink(tmp_path / "d", tmp_path / "dlink")
    state, events = watch_once(str(tmp_path), {})
    assert events == [("created", "real")]
    assert set(state) == {"real"}


def test_zero_iterations_never_sleeps(tmp_path):
    calls = []
    assert run_watch(str(tmp_path), 0, lambda: calls.append(1), lambda k, p: calls.append(2)) == 0
    assert calls == []


def test_empty_directory_snapshot(tmp_path):
    state, events = watch_once(str(tmp_path), {})
    assert state == {} and events == []
