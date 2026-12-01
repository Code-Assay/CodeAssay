import re

_PARAM = re.compile(r"^\{([A-Za-z_][A-Za-z0-9_]*)(?::([A-Za-z0-9_]+))?\}$")


def _compile(pattern: str) -> list[tuple[str, str | None]]:
    if not isinstance(pattern, str) or not pattern.startswith("/"):
        raise ValueError(f"pattern must start with '/': {pattern!r}")
    raw = pattern.split("/")[1:]
    parts: list[tuple[str, str | None]] = []
    names: set[str] = set()
    for index, segment in enumerate(raw):
        if segment == "":
            if index != len(raw) - 1:
                raise ValueError(f"empty segment in {pattern!r}")
            parts.append(("static", ""))
        elif "{" in segment or "}" in segment:
            found = _PARAM.match(segment)
            if not found:
                raise ValueError(f"malformed parameter segment: {segment!r}")
            name, converter = found.group(1), found.group(2) or "str"
            if found.group(2) is not None and converter not in ("int", "path"):
                raise ValueError(f"unknown converter: {converter!r}")
            if name in names:
                raise ValueError(f"duplicate parameter name: {name!r}")
            if converter == "path" and index != len(raw) - 1:
                raise ValueError("a path parameter must be the last segment")
            names.add(name)
            parts.append((converter, name))
        else:
            parts.append(("static", segment))
    return parts


def _match_parts(parts: list[tuple[str, str | None]], segments: list[str]) -> dict | None:
    captured: dict = {}
    for index, (kind, value) in enumerate(parts):
        if kind == "path":
            rest = "/".join(segments[index:])
            if not rest:
                return None
            captured[value] = rest
            return captured
        if index >= len(segments):
            return None
        segment = segments[index]
        if kind == "static":
            if segment != value:
                return None
        elif kind == "int":
            if not (segment.isascii() and segment.isdigit()):
                return None
            captured[value] = int(segment)
        elif segment == "":
            return None
        else:
            captured[value] = segment
    return captured if len(segments) == len(parts) else None


class Router:
    def __init__(self) -> None:
        self._routes: list[tuple[str, str, list, int, object]] = []

    def add(self, method: str, pattern: str, handler) -> None:
        parts = _compile(pattern)
        if any(m == method and p == pattern for m, p, _, _, _ in self._routes):
            raise ValueError(f"duplicate route: {method} {pattern}")
        static_count = sum(1 for kind, _ in parts if kind == "static")
        self._routes.append((method, pattern, parts, static_count, handler))

    def _matches(self, path: str):
        if not path.startswith("/"):
            return []
        segments = path.split("/")[1:]
        for method, _, parts, static_count, handler in self._routes:
            captured = _match_parts(parts, segments)
            if captured is not None:
                yield method, static_count, handler, captured

    def match(self, method: str, path: str) -> tuple[object, dict] | None:
        best = None
        for found_method, static_count, handler, captured in self._matches(path):
            if found_method == method and (best is None or static_count > best[0]):
                best = (static_count, (handler, captured))
        return best[1] if best else None

    def allowed_methods(self, path: str) -> list[str]:
        return sorted({method for method, _, _, _ in self._matches(path)})
