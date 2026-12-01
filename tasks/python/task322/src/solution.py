from typing import Any, Callable


class RuleEngine:
    def __init__(self) -> None:
        self._rules: dict[str, tuple[int, int, Callable[[dict], bool], Callable[[dict], Any]]] = {}
        self._order = 0

    def add_rule(
        self,
        name: str,
        condition: Callable[[dict], bool],
        action: Callable[[dict], Any],
        priority: int = 0,
    ) -> None:
        if not isinstance(name, str):
            raise TypeError("name must be str")
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise TypeError("priority must be int")
        if not callable(condition) or not callable(action):
            raise TypeError("condition and action must be callable")
        if name in self._rules:
            raise ValueError(f"duplicate rule: {name}")
        self._rules[name] = (priority, self._order, condition, action)
        self._order += 1

    def remove_rule(self, name: str) -> bool:
        return self._rules.pop(name, None) is not None

    def _ordered(self) -> list[tuple[str, Callable[[dict], bool], Callable[[dict], Any]]]:
        items = sorted(self._rules.items(), key=lambda item: (-item[1][0], item[1][1]))
        return [(name, rule[2], rule[3]) for name, rule in items]

    def run(self, facts: dict, mode: str = "first") -> list[tuple[str, Any]]:
        if not isinstance(facts, dict):
            raise TypeError("facts must be a dict")
        if mode not in ("first", "all"):
            raise ValueError(f"unknown mode: {mode!r}")
        results: list[tuple[str, Any]] = []
        for name, condition, action in self._ordered():
            if condition(facts):
                results.append((name, action(facts)))
                if mode == "first":
                    break
        return results

    def explain(self, facts: dict) -> list[tuple[str, bool]]:
        if not isinstance(facts, dict):
            raise TypeError("facts must be a dict")
        return [(name, bool(condition(facts))) for name, condition, _ in self._ordered()]
