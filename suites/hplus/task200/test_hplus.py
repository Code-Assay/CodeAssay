from src.solution import create_factory


def test_rule10_dark_checkbox_checked():
    """Rule 10: a dark checkbox renders '{x} ' + label when checked"""
    f = create_factory("dark")
    assert f.make_checkbox("Mute", checked=True).render() == "{x} Mute"
    assert f.make_checkbox("Wi-Fi on", True).render() == "{x} Wi-Fi on"


def test_rule11_dark_checkbox_not_checked():
    """Rule 11: and '{ } ' + label when not checked"""
    f = create_factory("dark")
    assert f.make_checkbox("Mute", checked=False).render() == "{ } Mute"
    assert f.make_checkbox("Wi-Fi on", False).render() == "{ } Wi-Fi on"
