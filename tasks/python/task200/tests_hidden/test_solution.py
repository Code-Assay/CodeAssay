import pytest

from src.solution import WidgetFactory, create_factory


def test_worked_example():
    f = create_factory("light")
    assert f.make_button("OK").render() == "[OK]"
    assert f.make_checkbox("Save", checked=True).render() == "[x] Save"
    assert f.make_checkbox("Save").render() == "[ ] Save"
    assert create_factory("dark").make_button("OK").render() == "{OK}"


def test_checkbox_default_is_unchecked_light():
    f = create_factory("light")
    assert f.make_checkbox("A").render() == "[ ] A"
    assert f.make_checkbox("A", True).render() == "[x] A"


def test_widgets_and_factory_expose_theme():
    light = create_factory("light")
    dark = create_factory("dark")
    assert isinstance(light, WidgetFactory)
    assert light.theme == "light"
    assert dark.theme == "dark"
    assert light.make_button("x").theme == "light"
    assert dark.make_checkbox("x").theme == "dark"


def test_empty_label_button_raises():
    with pytest.raises(ValueError):
        create_factory("light").make_button("")


def test_theme_match_is_case_sensitive():
    with pytest.raises(ValueError):
        create_factory("Light")
    with pytest.raises(ValueError):
        create_factory("DARK")


def test_single_character_label():
    assert create_factory("dark").make_button("x").render() == "{x}"
    assert create_factory("light").make_checkbox("y").render() == "[ ] y"
