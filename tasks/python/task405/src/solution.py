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
