import hashlib
import re

_HEX64 = re.compile(r"[0-9a-fA-F]{64}")


def _leaf_hash(leaf: bytes) -> bytes:
    if not isinstance(leaf, bytes):
        raise TypeError("leaves must be bytes")
    return hashlib.sha256(b"\x00" + leaf).digest()


def _node_hash(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def _levels(leaves: list[bytes]) -> list[list[bytes]]:
    if not leaves:
        raise ValueError("leaves must not be empty")
    level = [_leaf_hash(leaf) for leaf in leaves]
    levels = [level]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level = level + [level[-1]]
            levels[-1] = level
        level = [_node_hash(level[i], level[i + 1]) for i in range(0, len(level), 2)]
        levels.append(level)
    return levels


def merkle_root(leaves: list[bytes]) -> str:
    return _levels(leaves)[-1][0].hex()


def merkle_proof(leaves: list[bytes], index: int) -> list[tuple[str, str]]:
    levels = _levels(leaves)
    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(leaves):
        raise IndexError("leaf index out of range")
    proof = []
    for level in levels[:-1]:
        sibling = index ^ 1
        side = "L" if sibling < index else "R"
        proof.append((level[sibling].hex(), side))
        index //= 2
    return proof


def verify_proof(leaf: bytes, proof: list[tuple[str, str]], root_hex: str) -> bool:
    current = _leaf_hash(leaf)
    for sibling_hex, side in proof:
        if side not in ("L", "R"):
            raise ValueError("side must be 'L' or 'R'")
        if not isinstance(sibling_hex, str) or not _HEX64.fullmatch(sibling_hex):
            raise ValueError("sibling must be 64 hex characters")
        sibling = bytes.fromhex(sibling_hex)
        current = _node_hash(sibling, current) if side == "L" else _node_hash(current, sibling)
    return current.hex() == root_hex
