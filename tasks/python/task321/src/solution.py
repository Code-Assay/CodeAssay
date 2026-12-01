from typing import Any, Callable


class lazy_property:
    """Descriptor that computes a value once per instance and caches it."""

    def __init__(self, func: Callable[[Any], Any]) -> None:
        if not callable(func):
            raise TypeError("func must be callable")
        self.func = func
        self.name = getattr(func, "__name__", "")

    def __set_name__(self, owner: type, name: str) -> None:
        self.name = name

    def _keys(self) -> tuple[str, str]:
        return "_lazy_value_" + self.name, "_lazy_count_" + self.name

    def __get__(self, instance: Any, owner: type | None = None) -> Any:
        if instance is None:
            return self
        value_key, count_key = self._keys()
        state = instance.__dict__
        if value_key not in state:
            state[count_key] = state.get(count_key, 0) + 1
            state[value_key] = self.func(instance)
        return state[value_key]

    def __set__(self, instance: Any, value: Any) -> None:
        raise AttributeError(f"cannot assign to lazy property {self.name!r}")

    def __delete__(self, instance: Any) -> None:
        value_key, _ = self._keys()
        if value_key not in instance.__dict__:
            raise AttributeError(f"{self.name!r} is not cached")
        del instance.__dict__[value_key]


def compute_count(instance: Any, name: str) -> int:
    descriptor = None
    for klass in type(instance).__mro__:
        if name in vars(klass):
            descriptor = vars(klass)[name]
            break
    if not isinstance(descriptor, lazy_property):
        raise AttributeError(f"{name!r} is not a lazy_property")
    return instance.__dict__.get("_lazy_count_" + name, 0)
