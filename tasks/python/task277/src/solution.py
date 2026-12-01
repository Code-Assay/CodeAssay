import os
import struct
import zlib

MAGIC = b"SAR1"


class ArchiveError(ValueError):
    """The archive is malformed or an entry is unsafe."""


def _relative(path: str, root: str) -> str:
    root_real = os.path.realpath(root)
    full = os.path.realpath(path)
    if full != root_real and not full.startswith(root_real.rstrip(os.sep) + os.sep):
        raise ArchiveError(f"{path!r} is outside {root!r}")
    if not os.path.isfile(full):
        raise ArchiveError(f"{path!r} is not a regular file")
    return os.path.relpath(full, root_real).replace(os.sep, "/")


def pack(paths: list, root: str, out: str) -> int:
    entries = sorted((_relative(p, root), p) for p in paths)
    with open(out, "wb") as fh:
        fh.write(MAGIC)
        for rel, path in entries:
            with open(path, "rb") as src:
                content = src.read()
            name = rel.encode("utf-8")
            fh.write(struct.pack(">H", len(name)) + name)
            fh.write(struct.pack(">Q", len(content)) + struct.pack(">I", zlib.crc32(content)))
            fh.write(content)
    return len(entries)


def _entries(data: bytes):
    if data[:4] != MAGIC:
        raise ArchiveError("bad magic bytes")
    pos = 4
    while pos < len(data):
        if pos + 2 > len(data):
            raise ArchiveError("truncated archive")
        (name_len,) = struct.unpack(">H", data[pos:pos + 2])
        pos += 2
        if pos + name_len + 12 > len(data):
            raise ArchiveError("truncated archive")
        try:
            name = data[pos:pos + name_len].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ArchiveError("path is not valid UTF-8") from exc
        pos += name_len
        (size,) = struct.unpack(">Q", data[pos:pos + 8])
        (crc,) = struct.unpack(">I", data[pos + 8:pos + 12])
        pos += 12
        if pos + size > len(data):
            raise ArchiveError("truncated archive")
        yield name, size, crc, data[pos:pos + size]
        pos += size


def _safe(name: str) -> None:
    if not name or name.startswith("/") or ".." in name.split("/"):
        raise ArchiveError(f"unsafe path in archive: {name!r}")


def list_archive(archive: str) -> list:
    with open(archive, "rb") as fh:
        data = fh.read()
    return [(name, size) for name, size, _, _ in _entries(data)]


def unpack(archive: str, dest: str) -> list:
    with open(archive, "rb") as fh:
        data = fh.read()
    written = []
    for name, _, crc, content in _entries(data):
        _safe(name)
        if zlib.crc32(content) != crc:
            raise ArchiveError(f"CRC mismatch for {name!r}")
        target = os.path.join(dest, *name.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as out:
            out.write(content)
        written.append(name)
    return written
