import re

_URI = re.compile(r"^(?:([^:/?#]+):)?(?://([^/?#]*))?([^?#]*)(?:\?([^#]*))?(?:#(.*))?$", re.S)


def _split(text: str) -> tuple[str | None, str | None, str, str | None, str | None]:
    if not isinstance(text, str):
        raise TypeError("expected a str")
    match = _URI.match(text)
    scheme, authority, path, query, fragment = match.groups()
    return scheme, authority, path, query, fragment


def _remove_dot_segments(path: str) -> str:
    out: list[str] = []
    while path:
        if path.startswith("../"):
            path = path[3:]
        elif path.startswith("./"):
            path = path[2:]
        elif path.startswith("/./"):
            path = path[2:]
        elif path == "/.":
            path = "/"
        elif path.startswith("/../"):
            path = path[3:]
            if out:
                out.pop()
        elif path == "/..":
            path = "/"
            if out:
                out.pop()
        elif path in (".", ".."):
            path = ""
        else:
            end = path.find("/", 1)
            if end < 0:
                end = len(path)
            out.append(path[:end])
            path = path[end:]
    return "".join(out)


def _merge(base_authority: str | None, base_path: str, ref_path: str) -> str:
    if base_authority is not None and base_path == "":
        return "/" + ref_path
    return base_path[: base_path.rfind("/") + 1] + ref_path


def resolve(base: str, reference: str) -> str:
    b_scheme, b_auth, b_path, b_query, _ = _split(base)
    r_scheme, r_auth, r_path, r_query, r_frag = _split(reference)
    if b_scheme is None:
        raise ValueError("base URI must have a scheme")
    if r_scheme is not None:
        scheme, auth, path, query = r_scheme, r_auth, _remove_dot_segments(r_path), r_query
    elif r_auth is not None:
        scheme, auth, path, query = b_scheme, r_auth, _remove_dot_segments(r_path), r_query
    elif r_path == "":
        scheme, auth, path = b_scheme, b_auth, b_path
        query = r_query if r_query is not None else b_query
    elif r_path.startswith("/"):
        scheme, auth, path, query = b_scheme, b_auth, _remove_dot_segments(r_path), r_query
    else:
        merged = _merge(b_auth, b_path, r_path)
        scheme, auth, path, query = b_scheme, b_auth, _remove_dot_segments(merged), r_query
    result = scheme + ":"
    if auth is not None:
        result += "//" + auth
    result += path
    if query is not None:
        result += "?" + query
    if r_frag is not None:
        result += "#" + r_frag
    return result
