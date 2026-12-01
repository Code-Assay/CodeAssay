CRLF = b"\r\n"


def _read_line(body: bytes, pos: int) -> tuple[bytes, int]:
    end = body.find(CRLF, pos)
    if end < 0:
        raise ValueError("line without CRLF")
    return body[pos:end], end + 2


def decode_chunked(body: bytes) -> tuple[bytes, dict[str, str]]:
    if not isinstance(body, bytes):
        raise TypeError("body must be bytes")
    body = bytes(body)
    if not body:
        raise ValueError("empty body")
    pos = 0
    out = bytearray()
    while True:
        line, pos = _read_line(body, pos)
        size_text = line.split(b";", 1)[0].strip()
        if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
            raise ValueError(f"invalid chunk size: {size_text!r}")
        size = int(size_text, 16)
        if size < 0:
            raise ValueError("negative chunk size")
        if size == 0:
            break
        data = body[pos:pos + size]
        if len(data) < size:
            raise ValueError("truncated chunk data")
        pos += size
        if body[pos:pos + 2] != CRLF:
            raise ValueError("chunk data not followed by CRLF")
        pos += 2
        out.extend(data)
    trailers: dict[str, str] = {}
    while True:
        line, pos = _read_line(body, pos)
        if line == b"":
            break
        name, sep, value = line.partition(b":")
        if not sep:
            raise ValueError("trailer line without colon")
        trailers[name.decode("latin-1").strip().lower()] = value.decode("latin-1").strip()
    return bytes(out), trailers
