def parse_accept(header: str) -> list[tuple[str, float, dict[str, str]]]:
    entries: list[tuple[str, float, dict[str, str]]] = []
    for raw in header.split(","):
        raw = raw.strip()
        if not raw:
            continue
        parts = [p.strip() for p in raw.split(";")]
        media_type = parts[0].lower()
        if media_type.count("/") != 1:
            raise ValueError(f"invalid media type: {parts[0]!r}")
        q = 1.0
        params: dict[str, str] = {}
        for part in parts[1:]:
            if "=" not in part:
                raise ValueError(f"invalid parameter: {part!r}")
            name, _, value = part.partition("=")
            name = name.strip().lower()
            value = value.strip()
            if name == "q":
                q = float(value)
                if not 0.0 <= q <= 1.0:
                    raise ValueError(f"q out of range: {value!r}")
            else:
                params[name] = value
        entries.append((media_type, q, params))
    return entries


def _specificity(entry_type: str, wanted: str) -> int | None:
    if entry_type == wanted:
        return 2
    main, _, sub = entry_type.partition("/")
    if sub == "*":
        if main == "*":
            return 0
        if main == wanted.partition("/")[0]:
            return 1
    return None


def choose(header: str, available: list[str]) -> str | None:
    entries = parse_accept(header)
    best: tuple[int, float, int] | None = None
    winner: str | None = None
    for index, candidate in enumerate(available):
        wanted = candidate.lower()
        spec_q: tuple[int, float] | None = None
        for media_type, q, _ in entries:
            spec = _specificity(media_type, wanted)
            if spec is None:
                continue
            if spec_q is None or (spec, q) > spec_q:
                spec_q = (spec, q)
        if spec_q is None or spec_q[1] == 0.0:
            continue
        key = (spec_q[0], spec_q[1], -index)
        if best is None or key > best:
            best, winner = key, candidate
    return winner
