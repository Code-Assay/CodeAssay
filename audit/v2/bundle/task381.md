# task381: CORS Preflight Decision

## Description

Implement class CorsPolicy(allowed_origins: list[str], allowed_methods: list[str], allowed_headers: list[str], allow_credentials: bool = False, max_age: int = 600) with methods preflight(origin: str, method: str, request_headers: list[str]) -> dict | None and simple_response_headers(origin: str) -> dict. The constructor validates its inputs and raises ValueError on any problem: every origin pattern must be '*', an exact origin of the form scheme://host or scheme://host:port, or a wildcard subdomain pattern scheme://*.host or scheme://*.host:port, where the scheme is lowercase letters, digits, '+', '-', or '.' starting with a letter, the host is lowercase letters, digits, '.', or '-', and the port is digits, so uppercase letters, a path, a trailing '/', or a trailing newline are invalid (the whole pattern must match); the pattern '*' together with allow_credentials True is invalid; allowed_methods and allowed_headers must be lists of non-empty strings; max_age must be an int that is not a bool and is not negative. An origin matches a pattern when the pattern is '*', when the origin equals the exact pattern character for character, or, for a wildcard pattern, when the origin is the pattern with '*' replaced by one or more labels (non-empty text that may contain dots), so 'https://*.example.com' matches 'https://app.example.com' and 'https://a.b.example.com' but not 'https://example.com', 'https://.example.com', or 'http://app.example.com'; patterns are checked in list order and the first match decides. preflight returns None when no pattern matches the origin, when method is not in allowed_methods compared case-sensitively, or when any of request_headers is not in allowed_headers compared case-insensitively. Otherwise it returns {'Access-Control-Allow-Origin': '*' when the matched pattern is '*' and credentials are off, else the origin as given, 'Access-Control-Allow-Methods': allowed_methods joined by ', ' in list order, 'Access-Control-Allow-Headers': request_headers joined by ', ' in request order as given (an empty string for no headers), 'Access-Control-Max-Age': str(max_age)} and, when allow_credentials is True, also 'Access-Control-Allow-Credentials': 'true' and 'Vary': 'Origin'. simple_response_headers returns {} when the origin matches no pattern, and otherwise a dict with the same 'Access-Control-Allow-Origin' value and, when credentials are on, the same 'Access-Control-Allow-Credentials' and 'Vary' entries. Example: CorsPolicy(['https://*.example.com'], ['GET', 'POST'], ['content-type']).preflight('https://app.example.com', 'POST', ['Content-Type']) == {'Access-Control-Allow-Origin': 'https://app.example.com', 'Access-Control-Allow-Methods': 'GET, POST', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '600'} and the same policy returns None for the origin 'https://example.com'.

## Reference solution (src/solution.py)

```python
import re

_PATTERN = re.compile(r"([a-z][a-z0-9+.-]*)://(\*\.)?([a-z0-9.-]+)(:[0-9]+)?")


def _check_strings(items, what: str) -> None:
    if not isinstance(items, list) or not all(isinstance(i, str) and i for i in items):
        raise ValueError(f"{what} must be a list of non-empty strings")


class CorsPolicy:
    def __init__(
        self,
        allowed_origins: list[str],
        allowed_methods: list[str],
        allowed_headers: list[str],
        allow_credentials: bool = False,
        max_age: int = 600,
    ) -> None:
        _check_strings(allowed_origins, "allowed_origins")
        _check_strings(allowed_methods, "allowed_methods")
        _check_strings(allowed_headers, "allowed_headers")
        for pattern in allowed_origins:
            if pattern == "*":
                if allow_credentials:
                    raise ValueError("'*' cannot be combined with credentials")
            elif not _PATTERN.fullmatch(pattern):
                raise ValueError(f"invalid origin pattern: {pattern!r}")
        if isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0:
            raise ValueError("max_age must be a non-negative int")
        self.allowed_origins = list(allowed_origins)
        self.allowed_methods = list(allowed_methods)
        self.allowed_headers = {h.lower() for h in allowed_headers}
        self.allow_credentials = bool(allow_credentials)
        self.max_age = max_age

    def _match(self, origin: str) -> str | None:
        for pattern in self.allowed_origins:
            if pattern == "*" or pattern == origin:
                return pattern
            if "*" in pattern:
                prefix, suffix = pattern.split("*", 1)
                middle = origin[len(prefix):len(origin) - len(suffix)]
                if origin.startswith(prefix) and origin.endswith(suffix) and middle:
                    return pattern
        return None

    def _origin_headers(self, origin: str) -> dict | None:
        pattern = self._match(origin)
        if pattern is None:
            return None
        allow = "*" if pattern == "*" and not self.allow_credentials else origin
        headers = {"Access-Control-Allow-Origin": allow}
        if self.allow_credentials:
            headers["Access-Control-Allow-Credentials"] = "true"
            headers["Vary"] = "Origin"
        return headers

    def preflight(self, origin: str, method: str, request_headers: list[str]) -> dict | None:
        base = self._origin_headers(origin)
        if base is None or method not in self.allowed_methods:
            return None
        if any(h.lower() not in self.allowed_headers for h in request_headers):
            return None
        headers = {
            "Access-Control-Allow-Origin": base["Access-Control-Allow-Origin"],
            "Access-Control-Allow-Methods": ", ".join(self.allowed_methods),
            "Access-Control-Allow-Headers": ", ".join(request_headers),
            "Access-Control-Max-Age": str(self.max_age),
        }
        headers.update({k: v for k, v in base.items() if k not in headers})
        return headers

    def simple_response_headers(self, origin: str) -> dict:
        return self._origin_headers(origin) or {}
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import CorsPolicy


def test_example_from_description():
    policy = CorsPolicy(["https://*.example.com"], ["GET", "POST"], ["content-type"])
    assert policy.preflight("https://app.example.com", "POST", ["Content-Type"]) == {
        "Access-Control-Allow-Origin": "https://app.example.com",
        "Access-Control-Allow-Methods": "GET, POST",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Max-Age": "600",
    }
    assert policy.preflight("https://example.com", "POST", ["Content-Type"]) is None
    assert policy.preflight("http://app.example.com", "POST", ["Content-Type"]) is None


def test_star_pattern_without_credentials_returns_star():
    policy = CorsPolicy(["*"], ["GET"], ["x-a"], max_age=5)
    assert policy.preflight("https://any.org", "GET", ["X-A"]) == {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET",
        "Access-Control-Allow-Headers": "X-A",
        "Access-Control-Max-Age": "5",
    }
    assert policy.simple_response_headers("http://other") == {"Access-Control-Allow-Origin": "*"}


def test_star_with_credentials_raises_value_error():
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [], allow_credentials=True)
    with pytest.raises(ValueError):
        CorsPolicy(["https://a.com", "*"], ["GET"], [], allow_credentials=True)


def test_wildcard_needs_at_least_one_label():
    policy = CorsPolicy(["https://*.example.com"], ["GET"], [])
    assert policy.simple_response_headers("https://a.b.example.com") == {"Access-Control-Allow-Origin": "https://a.b.example.com"}
    assert policy.simple_response_headers("https://.example.com") == {}
    assert policy.simple_response_headers("https://example.com") == {}
    assert policy.simple_response_headers("https://app.example.com.evil") == {}


def test_invalid_origin_patterns_raise_value_error():
    for bad in ("Example.com", "https://Example.com", "example.com", "https://*example.com", "", "https://a.com/", "https://a.com/path"):
        with pytest.raises(ValueError):
            CorsPolicy([bad], ["GET"], [])


def test_method_is_case_sensitive_and_headers_are_not():
    policy = CorsPolicy(["https://a.com"], ["GET"], ["X-Token"])
    assert policy.preflight("https://a.com", "get", []) is None
    assert policy.preflight("https://a.com", "GET", ["x-token"])["Access-Control-Allow-Headers"] == "x-token"
    assert policy.preflight("https://a.com", "GET", ["X-TOKEN", "x-Token"])["Access-Control-Allow-Headers"] == "X-TOKEN, x-Token"


def test_credentials_add_headers_and_echo_origin():
    policy = CorsPolicy(["https://a.com"], ["PUT", "GET"], ["a"], allow_credentials=True, max_age=0)
    assert policy.preflight("https://a.com", "PUT", ["A"]) == {
        "Access-Control-Allow-Origin": "https://a.com",
        "Access-Control-Allow-Methods": "PUT, GET",
        "Access-Control-Allow-Headers": "A",
        "Access-Control-Max-Age": "0",
        "Access-Control-Allow-Credentials": "true",
        "Vary": "Origin",
    }


def test_max_age_validation():
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [], max_age=-1)
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [], max_age=True)
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [], max_age="600")


def test_simple_response_headers_match_and_mismatch():
    policy = CorsPolicy(["https://a.com", "https://b.com:8443"], ["GET"], [])
    assert policy.simple_response_headers("https://a.com") == {"Access-Control-Allow-Origin": "https://a.com"}
    assert policy.simple_response_headers("https://b.com:8443") == {"Access-Control-Allow-Origin": "https://b.com:8443"}
    assert policy.simple_response_headers("https://c.com") == {}
    assert policy.simple_response_headers("https://A.com") == {}


def test_port_must_match_exactly():
    policy = CorsPolicy(["https://a.com:8080", "http://*.b.com"], ["GET"], [])
    assert policy.simple_response_headers("https://a.com") == {}
    assert policy.simple_response_headers("https://a.com:8080") != {}
    assert policy.simple_response_headers("https://a.com:80800") == {}
    assert policy.simple_response_headers("http://x.b.com:81") == {}
    assert policy.simple_response_headers("http://x.b.com") != {}


def test_methods_and_headers_must_be_non_empty_strings():
    with pytest.raises(ValueError):
        CorsPolicy(["*"], [""], ["a"])
    with pytest.raises(ValueError):
        CorsPolicy(["*"], "GET", ["a"])
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [""])
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET", 5], [])
    with pytest.raises(ValueError):
        CorsPolicy(["HTTPS://a.com"], ["GET"], [])


def test_empty_request_headers_and_unknown_header():
    policy = CorsPolicy(["https://a.com"], ["GET"], ["x-a"])
    result = policy.preflight("https://a.com", "GET", [])
    assert result["Access-Control-Allow-Headers"] == ""
    assert "Vary" not in result
    assert policy.preflight("https://a.com", "GET", ["x-a", "x-b"]) is None


def test_first_matching_pattern_decides():
    policy = CorsPolicy(["https://a.com", "*"], ["GET"], [], max_age=0)
    assert policy.simple_response_headers("https://a.com") == {"Access-Control-Allow-Origin": "https://a.com"}
    assert policy.simple_response_headers("https://b.com") == {"Access-Control-Allow-Origin": "*"}
    reversed_policy = CorsPolicy(["*", "https://a.com"], ["GET"], [])
    assert reversed_policy.simple_response_headers("https://a.com") == {"Access-Control-Allow-Origin": "*"}


def test_credentials_with_wildcard_pattern_and_bad_scheme_patterns():
    policy = CorsPolicy(["https://*.a.com"], ["GET"], [], allow_credentials=True)
    assert policy.simple_response_headers("https://x.a.com") == {
        "Access-Control-Allow-Origin": "https://x.a.com",
        "Access-Control-Allow-Credentials": "true",
        "Vary": "Origin",
    }
    with pytest.raises(ValueError):
        CorsPolicy(["1http://a.com"], ["GET"], [])
    with pytest.raises(ValueError):
        CorsPolicy(["https://a.com:"], ["GET"], [])


def test_pattern_with_trailing_newline_is_invalid():
    with pytest.raises(ValueError):
        CorsPolicy(["https://a.com\n"], ["GET"], [])
    with pytest.raises(ValueError):
        CorsPolicy(["https://*.a.com\n"], ["GET"], [])
```
