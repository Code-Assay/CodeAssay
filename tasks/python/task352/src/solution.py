import math
import re

_WORD = re.compile(r"\b(LIMIT|OFFSET)\b", re.IGNORECASE)


def _strip_strings(sql: str) -> str:
    out, quoted = [], False
    for ch in sql:
        if ch == "'":
            quoted = not quoted
            continue
        if not quoted:
            out.append(ch)
    return "".join(out)


def _check_sql(sql: str) -> str:
    if not isinstance(sql, str):
        raise TypeError("sql must be a str")
    text = sql.strip()
    if not text.upper().startswith("SELECT"):
        raise ValueError("sql must be a SELECT statement")
    if ";" in text:
        raise ValueError("sql must not contain a semicolon")
    if _WORD.search(_strip_strings(text)):
        raise ValueError("sql must not contain LIMIT or OFFSET")
    return text


def paginate(conn, sql: str, params: tuple = (), page: int = 1, per_page: int = 10) -> dict:
    text = _check_sql(sql)
    for value, name in ((page, "page"), (per_page, "per_page")):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be an int >= 1")
    params = tuple(params)
    total = conn.execute(f"SELECT COUNT(*) FROM ({text}) AS sub", params).fetchone()[0]
    pages = max(1, math.ceil(total / per_page))
    cursor = conn.execute(f"{text} LIMIT ? OFFSET ?", params + (per_page, (page - 1) * per_page))
    names = [d[0] for d in cursor.description]
    items = [dict(zip(names, row)) for row in cursor.fetchall()]
    return {"items": items, "page": page, "per_page": per_page, "total": total, "pages": pages,
            "has_next": page < pages, "has_prev": page > 1}
