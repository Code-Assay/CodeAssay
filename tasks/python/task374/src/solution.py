import re

_TOKEN = re.compile(r"^[!#$%&'*+\-.^_`|~0-9A-Za-z]+$")


def parse_headers(raw: bytes) -> list[tuple[str, str]]:
    text = raw.decode("latin-1")
    if text.startswith("\r\n"):
        return []
    end = text.find("\r\n\r\n")
    if end < 0:
        raise ValueError("header block is not terminated by an empty line")
    headers: list[tuple[str, str]] = []
    for line in text[:end].split("\r\n"):
        if "\r" in line or "\n" in line:
            raise ValueError("bare CR or LF inside a header line")
        if line[:1] in (" ", "\t"):
            if not headers:
                raise ValueError("line fold before any header field")
            name, value = headers[-1]
            headers[-1] = (name, value + " " + line.strip())
            continue
        if ":" not in line:
            raise ValueError(f"header line without a colon: {line!r}")
        name, value = line.split(":", 1)
        name = name.strip()
        if not _TOKEN.match(name):
            raise ValueError(f"invalid header name: {name!r}")
        headers.append((name.lower(), value.strip()))
    return headers


def get_header(headers: list[tuple[str, str]], name: str) -> str | None:
    wanted = name.lower()
    for key, value in headers:
        if key.lower() == wanted:
            return value
    return None


def get_all(headers: list[tuple[str, str]], name: str) -> list[str]:
    wanted = name.lower()
    return [value for key, value in headers if key.lower() == wanted]


def combine(headers: list[tuple[str, str]]) -> dict[str, str | list[str]]:
    result: dict[str, str | list[str]] = {}
    for key, value in headers:
        key = key.lower()
        if key == "set-cookie":
            result.setdefault(key, []).append(value)
        elif key in result:
            result[key] = result[key] + ", " + value
        else:
            result[key] = value
    return result
