import pytest

from src.solution import WidgetFactory, create_factory


def test_dark_family_renders_braces():
    f = create_factory("dark")
    assert f.make_button("Go").render() == "{Go}"
    assert f.make_checkbox("Opt", checked=True).render() == "{x} Opt"
    assert f.make_checkbox("Opt", checked=False).render() == "{ } Opt"


def test_checkbox_default_is_unchecked_dark():
    f = create_factory("dark")
    assert f.make_checkbox("B").render() == "{ } B"


def test_unknown_theme_raises():
    with pytest.raises(ValueError):
        create_factory("sepia")
    with pytest.raises(ValueError):
        create_factory("")


def test_empty_label_checkbox_raises():
    with pytest.raises(ValueError):
        create_factory("dark").make_checkbox("", checked=True)


def test_label_with_spaces_is_kept_verbatim():
    f = create_factory("light")
    assert f.make_button("Save As").render() == "[Save As]"
    assert f.make_checkbox("Remember me", checked=True).render() == "[x] Remember me"


def test_factories_are_independent():
    light = create_factory("light")
    dark = create_factory("dark")
    lb = light.make_button("L")
    db = dark.make_button("D")
    assert lb.render() == "[L]"
    assert db.render() == "{D}"
    assert lb.theme != db.theme
