# task405: Directory Watcher Polling Loop

## Description

Implement watch_once(root: str, state: dict) -> tuple[dict, list[tuple[str, str]]] and run_watch(root: str, iterations: int, sleep, on_event) -> int. A snapshot maps each regular file under root (recursive, os.walk, symbolic links not followed) by its relative path with '/' separators to the tuple (size, mtime_ns) from os.stat. watch_once takes the previous snapshot as state and returns (new snapshot, events) where events holds ('created', path) for paths only in the new snapshot, ('deleted', path) for paths only in the old one, and ('modified', path) for paths whose tuple changed, sorted by path then kind. The state argument is not modified. A missing root raises FileNotFoundError. run_watch takes an initial snapshot without reporting events, then repeats iterations times: call sleep(), take a new snapshot with watch_once, and call on_event(kind, path) for each event in order. It returns the total number of events reported. iterations must be an int >= 0 (bool excluded; ValueError). Example: if a.txt exists before run_watch and b.txt is created by the injected sleep on the first iteration, run_watch(root, 2, sleep, on_event) calls on_event('created', 'b.txt') once and returns 1.

## Reference solution (src/solution.py)

```python
import os


def _snapshot(root: str) -> dict:
    if not os.path.isdir(root):
        raise FileNotFoundError(root)
    snap = {}
    for dirpath, _, filenames in os.walk(root, followlinks=False):
        for name in filenames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            st = os.stat(full)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            snap[rel] = (st.st_size, st.st_mtime_ns)
    return snap


def watch_once(root: str, state: dict) -> tuple:
    new = _snapshot(root)
    events = []
    for path in new.keys() - state.keys():
        events.append(("created", path))
    for path in state.keys() - new.keys():
        events.append(("deleted", path))
    for path in new.keys() & state.keys():
        if new[path] != state[path]:
            events.append(("modified", path))
    events.sort(key=lambda e: (e[1], e[0]))
    return new, events


def run_watch(root: str, iterations: int, sleep, on_event) -> int:
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 0:
        raise ValueError("iterations must be a non-negative int")
    state = _snapshot(root)
    total = 0
    for _ in range(iterations):
        sleep()
        state, events = watch_once(root, state)
        for kind, path in events:
            on_event(kind, path)
        total += len(events)
    return total
```

## Full test suite (tests/test_solution.py)

```python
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


def test_initial_snapshot_and_no_changes(tmp_path):
    touch(tmp_path / "x", "1")
    state, events = watch_once(str(tmp_path), {})
    assert events == [("created", "x")]
    assert set(state) == {"x"}
    assert isinstance(state["x"], tuple) and state["x"][0] == 1
    again, events = watch_once(str(tmp_path), state)
    assert events == [] and again == state


def test_state_is_not_modified(tmp_path):
    touch(tmp_path / "x", "1")
    state = {}
    watch_once(str(tmp_path), state)
    assert state == {}


def test_deleted_and_modified(tmp_path):
    touch(tmp_path / "keep", "1")
    touch(tmp_path / "gone", "1")
    state, _ = watch_once(str(tmp_path), {})
    os.remove(tmp_path / "gone")
    touch(tmp_path / "keep", "22")
    new, events = watch_once(str(tmp_path), state)
    assert events == [("deleted", "gone"), ("modified", "keep")]
    assert set(new) == {"keep"} and new["keep"][0] == 2


def test_modification_detected_by_mtime_with_same_size(tmp_path):
    f = tmp_path / "same"
    touch(f, "abc")
    state, _ = watch_once(str(tmp_path), {})
    os.utime(f, ns=(state["same"][1] + 1_000_000_000, state["same"][1] + 1_000_000_000))
    _, events = watch_once(str(tmp_path), state)
    assert events == [("modified", "same")]


def test_nested_paths_and_sorting(tmp_path):
    touch(tmp_path / "z.txt", "z")
    touch(tmp_path / "sub" / "deep" / "a.txt", "a")
    touch(tmp_path / "b.txt", "b")
    _, events = watch_once(str(tmp_path), {})
    assert events == [("created", "b.txt"), ("created", "sub/deep/a.txt"), ("created", "z.txt")]


def test_symlinks_are_ignored(tmp_path):
    touch(tmp_path / "real", "r")
    os.symlink(tmp_path / "real", tmp_path / "link")
    (tmp_path / "d").mkdir()
    os.symlink(tmp_path / "d", tmp_path / "dlink")
    state, events = watch_once(str(tmp_path), {})
    assert events == [("created", "real")]
    assert set(state) == {"real"}


def test_missing_root_and_bad_iterations(tmp_path):
    with pytest.raises(FileNotFoundError):
        watch_once(str(tmp_path / "nope"), {})
    with pytest.raises(FileNotFoundError):
        run_watch(str(tmp_path / "nope"), 1, lambda: None, lambda k, p: None)
    for bad in (-1, True, 1.0):
        with pytest.raises(ValueError):
            run_watch(str(tmp_path), bad, lambda: None, lambda k, p: None)


def test_zero_iterations_never_sleeps(tmp_path):
    calls = []
    assert run_watch(str(tmp_path), 0, lambda: calls.append(1), lambda k, p: calls.append(2)) == 0
    assert calls == []


def test_events_across_iterations_in_order(tmp_path):
    touch(tmp_path / "a", "1")
    log = []
    step = [0]

    def sleep():
        step[0] += 1
        if step[0] == 1:
            touch(tmp_path / "c", "3")
            touch(tmp_path / "b", "2")
        elif step[0] == 2:
            os.remove(tmp_path / "a")
            touch(tmp_path / "b", "22")

    total = run_watch(str(tmp_path), 3, sleep, lambda k, p: log.append((k, p)))
    assert total == 4
    assert log == [("created", "b"), ("created", "c"), ("deleted", "a"), ("modified", "b")]


def test_empty_directory_snapshot(tmp_path):
    state, events = watch_once(str(tmp_path), {})
    assert state == {} and events == []


def test_symlinked_directories_are_not_followed(tmp_path):
    (tmp_path / "real").mkdir()
    touch(tmp_path / "real" / "f", "1")
    os.symlink(tmp_path / "real", tmp_path / "linkdir")
    state, events = watch_once(str(tmp_path), {})
    assert events == [("created", "real/f")]
    assert set(state) == {"real/f"}
```
