import re
from urllib.parse import quote, unquote, urlsplit, urlunsplit

_BAD_ESCAPE = re.compile(r"%(?![0-9A-Fa-f]{2})")
_DEFAULT_PORTS = {"http": 80, "https": 443}


def _decode(text: str) -> str:
    text = text.replace("+", " ")
    if _BAD_ESCAPE.search(text):
        raise ValueError(f"invalid percent escape in {text!r}")
    try:
        return unquote(text, encoding="utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"invalid UTF-8 in {text!r}") from exc


def normalize_query(
    query: str,
    sort: bool = True,
    drop_empty: bool = False,
    blacklist: tuple[str, ...] = (),
) -> str:
    pairs: list[tuple[str, str]] = []
    for piece in query.split("&"):
        if piece == "":
            continue
        raw_key, _, raw_value = piece.partition("=")
        key, value = _decode(raw_key), _decode(raw_value)
        if key in blacklist:
            continue
        if drop_empty and value == "":
            continue
        pairs.append((key, value))
    if sort:
        pairs.sort(key=lambda kv: (kv[0], kv[1]))
    return "&".join(f"{quote(k, safe='')}={quote(v, safe='')}" for k, v in pairs)


def canonical_url(url: str, **kwargs) -> str:
    parts = urlsplit(url)
    scheme = parts.scheme.lower()
    host = parts.hostname
    if not scheme or not host:
        raise ValueError("url needs a scheme and a host")
    port = parts.port
    if ":" in host:
        host = f"[{host}]"
    netloc = host
    if port is not None and _DEFAULT_PORTS.get(scheme) != port:
        netloc = f"{host}:{port}"
    if "@" in parts.netloc:
        userinfo = parts.netloc.rpartition("@")[0]
        netloc = f"{userinfo}@{netloc}"
    query = normalize_query(parts.query, **kwargs)
    return urlunsplit((scheme, netloc, parts.path, query, parts.fragment))
