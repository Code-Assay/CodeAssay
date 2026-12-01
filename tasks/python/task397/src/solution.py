import threading


class LockGraph:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._held = {}   # thread id -> list of names in acquisition order
        self._edges = {}  # name -> set of names

    @staticmethod
    def _check(name) -> None:
        if not isinstance(name, str) or not name:
            raise ValueError("lock name must be a non-empty str")

    def acquire(self, name: str) -> None:
        self._check(name)
        tid = threading.get_ident()
        with self._lock:
            held = self._held.setdefault(tid, [])
            if name in held:
                raise RuntimeError(f"{name!r} is already held by this thread")
            for other in held:
                self._edges.setdefault(other, set()).add(name)
            self._edges.setdefault(name, set())
            held.append(name)

    def release(self, name: str) -> None:
        self._check(name)
        tid = threading.get_ident()
        with self._lock:
            held = self._held.get(tid, [])
            if name not in held:
                raise RuntimeError(f"{name!r} is not held by this thread")
            held.remove(name)

    def _reachable(self, start: str) -> set:
        seen = set()
        stack = [start]
        while stack:
            node = stack.pop()
            for nxt in self._edges.get(node, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return seen

    def would_deadlock(self, name: str) -> bool:
        self._check(name)
        tid = threading.get_ident()
        with self._lock:
            held = self._held.get(tid, [])
            if not held or name not in self._edges:
                return False
            return bool(self._reachable(name) & set(held))

    def cycles(self) -> list:
        with self._lock:
            found = set()

            def walk(start, node, path, seen):
                for nxt in sorted(self._edges.get(node, ())):
                    if nxt == start:
                        smallest = path.index(min(path))
                        found.add(tuple(path[smallest:] + path[:smallest]))
                    elif nxt not in seen and nxt > start:
                        walk(start, nxt, path + [nxt], seen | {nxt})

            for name in sorted(self._edges):
                walk(name, name, [name], {name})
            return sorted(list(c) for c in found)

    def edges(self) -> list:
        with self._lock:
            return sorted((a, b) for a, targets in self._edges.items() for b in targets)

    def held(self) -> list:
        with self._lock:
            return sorted(self._held.get(threading.get_ident(), []))
