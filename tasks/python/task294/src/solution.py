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
        self._claims: dict = {}       # position -> nodes that hash there, in add order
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
            claimants = self._claims.setdefault(pos, [])
            if node not in claimants:
                claimants.append(node)
            if pos in self._owner:
                continue  # the earlier node keeps the point
            self._owner[pos] = node
            bisect.insort(self._points, pos)

    def remove_node(self, node: str) -> None:
        self._check_node(node)
        if node not in self._nodes:
            raise KeyError(node)
        self._nodes.discard(node)
        for i in range(self._replicas):
            pos = _point(f"{node}#{i}")
            claimants = self._claims.get(pos, [])
            if node in claimants:
                claimants.remove(node)
            if self._owner.get(pos) != node:
                continue
            if claimants:
                self._owner[pos] = claimants[0]  # the point passes to the next node that hashed there
                continue
            del self._owner[pos]
            del self._claims[pos]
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
