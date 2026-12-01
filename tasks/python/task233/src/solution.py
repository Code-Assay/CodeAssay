"""k-anonymity password breach check over SHA-1 prefixes."""

import hashlib


def sha1_prefix(password: str) -> tuple:
    if not isinstance(password, str):
        raise TypeError("password must be str")
    digest = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    return digest[:5], digest[5:]


def _parse_line(line: str) -> tuple:
    if ":" not in line:
        raise ValueError("malformed range line: " + line)
    suffix, count = line.split(":", 1)
    if not count.isdigit() or not count.isascii():
        raise ValueError("malformed count: " + count)
    return suffix.upper(), int(count)


def is_breached(password: str, range_lookup) -> int:
    if not isinstance(password, str):
        raise TypeError("password must be str")
    if password == "":
        raise ValueError("password must not be empty")
    prefix, suffix = sha1_prefix(password)
    result = 0
    found = False
    for raw in range_lookup(prefix):
        line = raw.strip()
        if not line:
            continue
        line_suffix, count = _parse_line(line)
        if not found and line_suffix == suffix:
            result = count
            found = True
    return result
