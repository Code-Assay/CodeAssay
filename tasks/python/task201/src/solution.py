from __future__ import annotations


class Beverage:
    def cost(self) -> float:
        raise NotImplementedError

    def description(self) -> str:
        raise NotImplementedError


class Espresso(Beverage):
    def cost(self) -> float:
        return 2.00

    def description(self) -> str:
        return "Espresso"


class Tea(Beverage):
    def cost(self) -> float:
        return 1.50

    def description(self) -> str:
        return "Tea"


class _Wrapper(Beverage):
    extra = 0.0

    def __init__(self, beverage: Beverage) -> None:
        if not isinstance(beverage, Beverage):
            raise TypeError("can only wrap a Beverage")
        self._inner = beverage

    def name(self) -> str:
        return type(self).__name__

    def cost(self) -> float:
        return round(self._inner.cost() + self.extra, 2)

    def description(self) -> str:
        return f"{self._inner.description()}, {self.name()}"


class Milk(_Wrapper):
    extra = 0.50


class Sugar(_Wrapper):
    extra = 0.20


class Syrup(_Wrapper):
    extra = 0.70

    def __init__(self, beverage: Beverage, flavor: str) -> None:
        super().__init__(beverage)
        self.flavor = flavor

    def name(self) -> str:
        return f"Syrup({self.flavor})"
