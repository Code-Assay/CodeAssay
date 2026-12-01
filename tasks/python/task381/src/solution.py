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
