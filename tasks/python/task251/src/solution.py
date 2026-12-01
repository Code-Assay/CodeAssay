CRLF = b"\r\n"


def _split_params(value: str) -> list[str]:
    pieces, buf, quoted = [], [], False
    for ch in value:
        if ch == '"':
            quoted = not quoted
        if ch == ";" and not quoted:
            pieces.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    pieces.append("".join(buf))
    return [p.strip() for p in pieces]


def _params(value: str) -> tuple[str, dict[str, str]]:
    pieces = _split_params(value)
    params: dict[str, str] = {}
    for piece in pieces[1:]:
        name, sep, val = piece.partition("=")
        if not sep:
            continue
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] == '"':
            val = val[1:-1]
        params[name.strip().lower()] = val
    return pieces[0].lower(), params


def _headers(block: bytes) -> dict[str, str]:
    headers: dict[str, str] = {}
    for line in block.split(CRLF):
        if not line:
            continue
        name, sep, value = line.decode("latin-1").partition(":")
        if not sep:
            raise ValueError(f"header line without colon: {line!r}")
        headers[name.strip().lower()] = value.strip()
    return headers


def _part(raw: bytes) -> dict:
    head, sep, data = raw.partition(CRLF + CRLF)
    if not sep:
        head, data = raw, b""
    headers = _headers(head)
    disposition = headers.get("content-disposition")
    if disposition is None:
        raise ValueError("part without Content-Disposition")
    kind, params = _params(disposition)
    if kind != "form-data" or "name" not in params:
        raise ValueError("Content-Disposition must be form-data with a name")
    return {
        "name": params["name"],
        "filename": params.get("filename"),
        "content_type": headers.get("content-type", "text/plain"),
        "data": data,
    }


def _next_delimiter(body: bytes, delim: bytes, pos: int) -> tuple[int, bool]:
    """Find the next delimiter line at or after pos: (index, is_closing) or (-1, False)."""
    while True:
        i = body.find(delim, pos)
        if i < 0:
            return -1, False
        if i == 0 or body[i - 2:i] == CRLF:
            after = body[i + len(delim):i + len(delim) + 2]
            if after == b"--":
                return i, True
            if after == CRLF:
                return i, False
        pos = i + 1


def parse_multipart(body: bytes, boundary: str) -> list[dict]:
    if not isinstance(body, bytes):
        raise TypeError("body must be bytes")
    if not isinstance(boundary, str) or not 1 <= len(boundary) <= 70:
        raise ValueError("boundary must be 1 to 70 characters")
    delim = b"--" + boundary.encode()
    parts = []
    pos, closing = _next_delimiter(body, delim, 0)
    while pos >= 0 and not closing:
        start = pos + len(delim) + 2
        nxt, closing = _next_delimiter(body, delim, start)
        if nxt < 0:
            break
        parts.append(_part(body[start:nxt - 2]))
        pos = nxt
    if pos < 0 or not closing:
        raise ValueError("missing closing delimiter")
    return parts
