INT_DIRECTIVES = {"max-age", "s-maxage", "stale-while-revalidate"}
FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "public", "immutable"}


def parse_cache_control(value: str) -> dict:
    if not isinstance(value, str):
        raise TypeError("header value must be a str")
    directives: dict = {}
    for item in value.split(","):
        item = item.strip()
        if not item:
            continue
        name, sep, raw = item.partition("=")
        name = name.strip().lower()
        raw = raw.strip()
        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
            raw = raw[1:-1]
        if name in directives:
            continue
        if name in INT_DIRECTIVES:
            if not sep or not raw.isdigit():
                raise ValueError(f"{name} needs a non-negative integer value")
            directives[name] = int(raw)
        elif name in FLAG_DIRECTIVES or not sep:
            directives[name] = True
        else:
            directives[name] = raw
    return directives


def is_fresh(directives: dict, age_seconds: int, shared: bool = False) -> bool:
    if not isinstance(age_seconds, int) or isinstance(age_seconds, bool) or age_seconds < 0:
        raise ValueError("age_seconds must be a non-negative int")
    if "no-store" in directives or "no-cache" in directives:
        return False
    if shared and "s-maxage" in directives:
        lifetime = directives["s-maxage"]
    else:
        lifetime = directives.get("max-age")
    if lifetime is None:
        return False
    return age_seconds < lifetime
