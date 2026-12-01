# task378: Query Parameter Normalizer

## Description

Implement normalize_query(query: str, sort: bool = True, drop_empty: bool = False, blacklist: tuple[str, ...] = ()) -> str and canonical_url(url: str, **kwargs) -> str. normalize_query parses an application/x-www-form-urlencoded query: pairs are separated by '&' and pieces that are empty (from a leading, trailing, or doubled '&') are skipped; each pair is split at its first '=' and a pair without '=' has an empty value; in every key and value '+' becomes a space and percent escapes are decoded as UTF-8; a '%' that is not followed by two hexadecimal digits, or a decoded byte sequence that is not valid UTF-8, raises ValueError. Pairs whose decoded key is in blacklist are removed; pairs whose decoded value is empty are removed when drop_empty is True; when sort is True the pairs are sorted by decoded key then decoded value, and when sort is False the input order is kept; the sort is stable. Each key and value is then re-encoded with percent-encoding that leaves only the unreserved characters (letters, digits, '-', '.', '_', '~') unchanged and encodes every other character as its UTF-8 bytes in uppercase %XX form, so a space becomes %20, and the pairs are joined as key=value with '&'. An empty key is kept. canonical_url splits the url with urllib.parse.urlsplit, lowercases the scheme and host, drops the port when it is 80 for http or 443 for https, applies normalize_query with the same keyword arguments to the query part, and rebuilds the URL with the path, user information (an empty user information part before '@' included), and fragment unchanged; when the normalized query is empty no '?' is emitted. A url without a scheme or without a host raises ValueError, and an invalid port raises ValueError. Example: normalize_query('b=2&a=1&a=%20x') == 'a=%20x&a=1&b=2' and canonical_url('HTTP://Example.COM:80/p?z=1&y=2') == 'http://example.com/p?y=2&z=1'.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import canonical_url, normalize_query


def test_example_from_description():
    assert normalize_query("b=2&a=1&a=%20x") == "a=%20x&a=1&b=2"
    assert canonical_url("HTTP://Example.COM:80/p?z=1&y=2") == "http://example.com/p?y=2&z=1"


def test_plus_becomes_space_and_unreserved_stay_plain():
    assert normalize_query("q=a+b&x=%7E&y=A-b.c_d~") == "q=a%20b&x=~&y=A-b.c_d~"
    assert normalize_query("k%2Bv=1") == "k%2Bv=1"
    assert normalize_query("a=%2f") == "a=%2F"


def test_invalid_percent_escape_raises_value_error():
    with pytest.raises(ValueError):
        normalize_query("a=%zz")
    with pytest.raises(ValueError):
        normalize_query("a=%4")
    with pytest.raises(ValueError):
        normalize_query("a%=1")


def test_empty_query_and_url_without_query():
    assert normalize_query("") == ""
    assert normalize_query("&&") == ""
    assert canonical_url("https://X.com/p?") == "https://x.com/p"
    assert canonical_url("https://X.com/p") == "https://x.com/p"
    assert canonical_url("https://x.com/p?a=1", blacklist=("a",)) == "https://x.com/p"


def test_invalid_utf8_raises_value_error():
    with pytest.raises(ValueError):
        normalize_query("a=%ff")
    with pytest.raises(ValueError):
        normalize_query("%c3=1")


def test_pair_without_equals_and_drop_empty():
    assert normalize_query("flag&a=1") == "a=1&flag="
    assert normalize_query("flag&a=1&b=", drop_empty=True) == "a=1"
    assert normalize_query("flag&a=1&b=", drop_empty=False) == "a=1&b=&flag="


def test_blacklist_and_unsorted_order():
    assert normalize_query("z=1&utm=x&a=2", sort=False, blacklist=("utm",)) == "z=1&a=2"
    assert normalize_query("z=1&utm=x&a=2", blacklist=("utm",)) == "a=2&z=1"
    assert normalize_query("u%74m=x&a=2", blacklist=("utm",)) == "a=2"


def test_url_without_scheme_or_host_raises_value_error():
    with pytest.raises(ValueError):
        canonical_url("example.com/p?a=1")
    with pytest.raises(ValueError):
        canonical_url("http:///p?a=1")
    with pytest.raises(ValueError):
        canonical_url("/p?a=1")


def test_default_ports_are_removed_only_for_matching_scheme():
    assert canonical_url("https://a.com:443/p") == "https://a.com/p"
    assert canonical_url("https://a.com:8443/p") == "https://a.com:8443/p"
    assert canonical_url("https://a.com:80/p") == "https://a.com:80/p"
    assert canonical_url("http://a.com:443/p") == "http://a.com:443/p"
    assert canonical_url("ftp://a.com:21/p") == "ftp://a.com:21/p"


def test_doubled_ampersand_and_empty_key():
    assert normalize_query("a=1&&b=2&") == "a=1&b=2"
    assert normalize_query("=v&a=1") == "=v&a=1"
    assert normalize_query("=") == "="


def test_invalid_port_raises_value_error():
    with pytest.raises(ValueError):
        canonical_url("http://a.com:abc/p")
    with pytest.raises(ValueError):
        canonical_url("http://a.com:70000/p")


def test_unicode_is_encoded_as_uppercase_utf8_escapes():
    assert normalize_query("n=caf%C3%A9") == "n=caf%C3%A9"
    assert normalize_query("n=caf%c3%a9") == "n=caf%C3%A9"
    assert normalize_query("n=café") == "n=caf%C3%A9"


def test_sort_by_key_then_value_and_stable_when_unsorted():
    assert normalize_query("a=2&a=1&a=1&b=0") == "a=1&a=1&a=2&b=0"
    assert normalize_query("b=1&a=2&b=0", sort=False) == "b=1&a=2&b=0"
    assert normalize_query("a=b&a=a%20") == "a=a%20&a=b"
    assert normalize_query("a=10&a=9") == "a=10&a=9"


def test_canonical_url_keeps_path_userinfo_and_fragment():
    url = "HTTPS://User:Pw@Example.com:443/A/B?b=&a=1#Frag"
    assert canonical_url(url) == "https://User:Pw@example.com/A/B?a=1&b=#Frag"
    assert canonical_url(url, drop_empty=True) == "https://User:Pw@example.com/A/B?a=1#Frag"
    assert canonical_url(url, sort=False) == "https://User:Pw@example.com/A/B?b=&a=1#Frag"


def test_ipv6_host_keeps_its_brackets():
    assert canonical_url("HTTP://[::1]:8080/p") == "http://[::1]:8080/p"
    assert canonical_url("http://[2001:DB8::1]:80/p") == "http://[2001:db8::1]/p"


def test_empty_userinfo_is_preserved():
    assert canonical_url("http://@Example.com/p") == "http://@example.com/p"
    assert canonical_url("http://:@Example.com:80/p?b=1&a=2") == "http://:@example.com/p?a=2&b=1"
```
