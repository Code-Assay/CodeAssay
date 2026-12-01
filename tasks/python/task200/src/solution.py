from __future__ import annotations

_BRACKETS = {"light": ("[", "]"), "dark": ("{", "}")}


class Widget:
    def __init__(self, theme: str, label: str) -> None:
        if label == "":
            raise ValueError("label must not be empty")
        self.theme = theme
        self.label = label


class Button(Widget):
    def render(self) -> str:
        left, right = _BRACKETS[self.theme]
        return f"{left}{self.label}{right}"


class Checkbox(Widget):
    def __init__(self, theme: str, label: str, checked: bool) -> None:
        super().__init__(theme, label)
        self.checked = checked

    def render(self) -> str:
        left, right = _BRACKETS[self.theme]
        mark = "x" if self.checked else " "
        return f"{left}{mark}{right} {self.label}"


class WidgetFactory:
    theme = ""

    def make_button(self, label: str) -> Button:
        return Button(self.theme, label)

    def make_checkbox(self, label: str, checked: bool = False) -> Checkbox:
        return Checkbox(self.theme, label, checked)


class LightFactory(WidgetFactory):
    theme = "light"


class DarkFactory(WidgetFactory):
    theme = "dark"


def create_factory(theme: str) -> WidgetFactory:
    if theme == "light":
        return LightFactory()
    if theme == "dark":
        return DarkFactory()
    raise ValueError(f"unknown theme: {theme!r}")
