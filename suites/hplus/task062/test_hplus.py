import hashlib

from src.solution import find_duplicates


def test_rule01_keys_are_sha256_hex_hashes_of_the_content(tmp_path):
    """Rule 1: returns a dict mapping SHA-256 hex hash"""
    first = b"alpha\nbeta\n"
    second = bytes(range(256))
    (tmp_path / "one.txt").write_bytes(first)
    (tmp_path / "two.txt").write_bytes(first)
    (tmp_path / "p.bin").write_bytes(second)
    (tmp_path / "q.bin").write_bytes(second)
    (tmp_path / "single.txt").write_bytes(b"no second copy")
    result = find_duplicates(str(tmp_path))
    expected = {hashlib.sha256(first).hexdigest(), hashlib.sha256(second).hexdigest()}
    assert {key.lower() for key in result} == expected
