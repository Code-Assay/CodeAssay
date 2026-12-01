import hashlib
import math


class BloomFilter:
    """Standard Bloom filter with double hashing over SHA-256."""

    def __init__(self, capacity: int, error_rate: float) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be an int >= 1")
        if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
            raise ValueError("error_rate must be strictly between 0 and 1")
        self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
        self._k = max(1, round(self._m / capacity * math.log(2)))
        self._bits = bytearray(math.ceil(self._m / 8))
        self.count = 0

    @property
    def m(self) -> int:
        return self._m

    @property
    def k(self) -> int:
        return self._k

    @property
    def bits(self) -> bytearray:
        return self._bits

    def _positions(self, item) -> list:
        digest = hashlib.sha256(str(item).encode("utf-8")).digest()
        h1 = int.from_bytes(digest[:8], "big")
        h2 = int.from_bytes(digest[8:16], "big")
        return [(h1 + i * h2) % self._m for i in range(self._k)]

    def add(self, item) -> None:
        for pos in self._positions(item):
            self._bits[pos // 8] |= 1 << (pos % 8)
        self.count += 1

    def __contains__(self, item) -> bool:
        return all(self._bits[pos // 8] & (1 << (pos % 8)) for pos in self._positions(item))

    def union(self, other: "BloomFilter") -> "BloomFilter":
        if self._m != other._m or self._k != other._k:
            raise ValueError("filters must have the same m and k")
        merged = BloomFilter.__new__(BloomFilter)
        merged._m, merged._k = self._m, self._k
        merged._bits = bytearray(a | b for a, b in zip(self._bits, other._bits))
        merged.count = self.count + other.count
        return merged

    def estimated_false_positive_rate(self) -> float:
        return (1 - math.exp(-self._k * self.count / self._m)) ** self._k
