class Expr:
    _fields: tuple[str, ...] = ()

    def _key(self) -> tuple: return (type(self).__name__,) + tuple(getattr(self, f) for f in self._fields)
    def __eq__(self, other: object) -> bool: return isinstance(other, Expr) and self._key() == other._key()
    def __hash__(self) -> int: return hash(self._key())
    def simplify(self) -> "Expr": return self

    def variables(self) -> list[str]:
        names: set[str] = set()
        for child in (getattr(self, f) for f in self._fields):
            names.update(child.variables() if isinstance(child, Expr) else ())
        return sorted(names)


def _child(value: object) -> Expr:
    if not isinstance(value, Expr):
        raise TypeError("child must be an Expr")
    return value


class _Leaf(Expr):
    _type: type = object

    def __init__(self, value: object) -> None:
        if not isinstance(value, self._type):
            raise TypeError(f"{self._fields[0]} must be {self._type.__name__}")
        setattr(self, self._fields[0], value)


class Var(_Leaf):
    _fields, _type = ("name",), str

    def evaluate(self, env: dict[str, bool]) -> bool:
        value = env[self.name]
        if not isinstance(value, bool):
            raise TypeError(f"value of {self.name!r} must be bool")
        return value

    def variables(self) -> list[str]: return [self.name]
    def to_string(self) -> str: return self.name


class Const(_Leaf):
    _fields, _type = ("value",), bool

    def evaluate(self, env: dict[str, bool]) -> bool: return self.value
    def to_string(self) -> str: return "true" if self.value else "false"


class Not(Expr):
    _fields = ("expr",)

    def __init__(self, expr: Expr) -> None: self.expr = _child(expr)
    def evaluate(self, env: dict[str, bool]) -> bool: return not self.expr.evaluate(env)
    def to_string(self) -> str: return "!" + self.expr.to_string()

    def simplify(self) -> Expr:
        inner = self.expr.simplify()
        if isinstance(inner, Const):
            return Const(not inner.value)
        return inner.expr if isinstance(inner, Not) else Not(inner)


class _Binary(Expr):
    _fields = ("left", "right")
    _symbol, _absorb = "", False  # _absorb is the constant that fixes the result alone

    def __init__(self, left: Expr, right: Expr) -> None: self.left, self.right = _child(left), _child(right)
    def to_string(self) -> str: return f"({self.left.to_string()} {self._symbol} {self.right.to_string()})"

    def evaluate(self, env: dict[str, bool]) -> bool:
        left, right = self.left.evaluate(env), self.right.evaluate(env)
        return (left or right) if self._absorb else (left and right)

    def simplify(self) -> Expr:
        left, right = self.left.simplify(), self.right.simplify()
        for side, other in ((left, right), (right, left)):
            if isinstance(side, Const):
                return side if side.value == self._absorb else other
        return type(self)(left, right)


class And(_Binary):
    _symbol, _absorb = "&", False


class Or(_Binary):
    _symbol, _absorb = "|", True
