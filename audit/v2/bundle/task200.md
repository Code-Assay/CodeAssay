# task200: Abstract Factory (Themed Widgets)

## Description

Implement the Abstract Factory pattern for themed widgets. create_factory(theme: str) -> WidgetFactory returns a factory for the theme 'light' or 'dark' and raises ValueError for any other value; the match is exact and case sensitive, so 'Light' raises ValueError. WidgetFactory is the base class of both factories and exposes a theme attribute holding 'light' or 'dark'. A factory has make_button(label: str) and make_checkbox(label: str, checked: bool = False). Each returns a widget object with a theme attribute equal to the factory theme and a render() -> str method. A light button renders '[' + label + ']' and a light checkbox renders '[x] ' + label when checked and '[ ] ' + label when not checked. A dark button renders '{' + label + '}' and a dark checkbox renders '{x} ' + label when checked and '{ } ' + label when not checked. A factory only ever produces widgets of its own theme, so widgets from different families cannot be mixed. An empty label (the empty string) raises ValueError in make_button and make_checkbox. For example, f = create_factory('light'); f.make_button('OK').render() == '[OK]'; f.make_checkbox('Save', checked=True).render() == '[x] Save'; f.make_checkbox('Save').render() == '[ ] Save'; and create_factory('dark').make_button('OK').render() == '{OK}'.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import WidgetFactory, create_factory


def test_worked_example():
    f = create_factory("light")
    assert f.make_button("OK").render() == "[OK]"
    assert f.make_checkbox("Save", checked=True).render() == "[x] Save"
    assert f.make_checkbox("Save").render() == "[ ] Save"
    assert create_factory("dark").make_button("OK").render() == "{OK}"


def test_dark_family_renders_braces():
    f = create_factory("dark")
    assert f.make_button("Go").render() == "{Go}"
    assert f.make_checkbox("Opt", checked=True).render() == "{x} Opt"
    assert f.make_checkbox("Opt", checked=False).render() == "{ } Opt"


def test_checkbox_default_is_unchecked_light():
    f = create_factory("light")
    assert f.make_checkbox("A").render() == "[ ] A"
    assert f.make_checkbox("A", True).render() == "[x] A"


def test_checkbox_default_is_unchecked_dark():
    f = create_factory("dark")
    assert f.make_checkbox("B").render() == "{ } B"


def test_widgets_and_factory_expose_theme():
    light = create_factory("light")
    dark = create_factory("dark")
    assert isinstance(light, WidgetFactory)
    assert light.theme == "light"
    assert dark.theme == "dark"
    assert light.make_button("x").theme == "light"
    assert dark.make_checkbox("x").theme == "dark"


def test_unknown_theme_raises():
    with pytest.raises(ValueError):
        create_factory("sepia")
    with pytest.raises(ValueError):
        create_factory("")


def test_empty_label_button_raises():
    with pytest.raises(ValueError):
        create_factory("light").make_button("")


def test_empty_label_checkbox_raises():
    with pytest.raises(ValueError):
        create_factory("dark").make_checkbox("", checked=True)


def test_theme_match_is_case_sensitive():
    with pytest.raises(ValueError):
        create_factory("Light")
    with pytest.raises(ValueError):
        create_factory("DARK")


def test_label_with_spaces_is_kept_verbatim():
    f = create_factory("light")
    assert f.make_button("Save As").render() == "[Save As]"
    assert f.make_checkbox("Remember me", checked=True).render() == "[x] Remember me"


def test_single_character_label():
    assert create_factory("dark").make_button("x").render() == "{x}"
    assert create_factory("light").make_checkbox("y").render() == "[ ] y"


def test_factories_are_independent():
    light = create_factory("light")
    dark = create_factory("dark")
    lb = light.make_button("L")
    db = dark.make_button("D")
    assert lb.render() == "[L]"
    assert db.render() == "{D}"
    assert lb.theme != db.theme
```
