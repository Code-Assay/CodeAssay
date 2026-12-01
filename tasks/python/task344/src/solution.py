import re

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_OPS = ("=", "!=", "<", "<=", ">", ">=", "LIKE", "IN")


def _ident(name):
    if not isinstance(name, str) or not _IDENT_RE.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return '"' + name + '"'


def _count(n, label):
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError(f"{label} must be a non-negative int")
    return n


class SelectBuilder:
    def __init__(self, table, cols=(), where=(), order=None, limit=None, offset=None):
        self._table = _ident(table)
        self._cols = tuple(cols)
        self._where = tuple(where)
        self._order = order
        self._limit = limit
        self._offset = offset

    def _copy(self, **changes):
        state = {"cols": self._cols, "where": self._where, "order": self._order,
                 "limit": self._limit, "offset": self._offset}
        state.update(changes)
        clone = SelectBuilder.__new__(SelectBuilder)
        clone._table = self._table
        clone._cols, clone._where, clone._order = state["cols"], state["where"], state["order"]
        clone._limit, clone._offset = state["limit"], state["offset"]
        return clone

    def columns(self, *names):
        return self._copy(cols=tuple(_ident(n) for n in names))

    def where(self, column, op, value):
        col = _ident(column)
        if op not in _OPS:
            raise ValueError(f"unsupported operator: {op!r}")
        if op == "IN":
            if not isinstance(value, (list, tuple)) or len(value) == 0:
                raise ValueError("IN requires a non-empty list or tuple")
            clause = f"{col} IN ({', '.join('?' for _ in value)})"
            params = tuple(value)
        else:
            clause = f"{col} {op} ?"
            params = (value,)
        return self._copy(where=self._where + ((clause, params),))

    def order_by(self, column, direction="asc"):
        col = _ident(column)
        if not isinstance(direction, str) or direction.upper() not in ("ASC", "DESC"):
            raise ValueError("direction must be asc or desc")
        return self._copy(order=(col, direction.upper()))

    def limit(self, n):
        return self._copy(limit=_count(n, "limit"))

    def offset(self, n):
        return self._copy(offset=_count(n, "offset"))

    def build(self):
        if self._offset is not None and self._limit is None:
            raise ValueError("offset requires a limit")
        sql = f"SELECT {', '.join(self._cols) or '*'} FROM {self._table}"
        params = []
        if self._where:
            sql += " WHERE " + " AND ".join(clause for clause, _ in self._where)
            for _, values in self._where:
                params.extend(values)
        if self._order is not None:
            sql += f" ORDER BY {self._order[0]} {self._order[1]}"
        if self._limit is not None:
            sql += " LIMIT ?"
            params.append(self._limit)
        if self._offset is not None:
            sql += " OFFSET ?"
            params.append(self._offset)
        return sql, tuple(params)
