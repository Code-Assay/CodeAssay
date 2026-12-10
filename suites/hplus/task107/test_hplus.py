import pytest

from src.solution import assert_dict_subset


def test_rule02_value_that_differs_raises_assertion_error():
    """Rule 2: with an equal value"""
    with pytest.raises(AssertionError):
        assert_dict_subset({"n": 5, "m": 6}, {"n": 5, "m": 7})
    with pytest.raises(AssertionError):
        assert_dict_subset({"s": "1"}, {"s": 1})
    with pytest.raises(AssertionError):
        assert_dict_subset({"items": [1, 2]}, {"items": [2, 1]})


def test_rule04_returns_none_when_expected_is_a_subset():
    """Rule 4: It returns None (passes silently) when expected is a subset"""
    assert assert_dict_subset({"p": 1, "q": [2, 3]}, {"q": [2, 3]}) is None
    assert assert_dict_subset({"p": 1}, {"p": 1}) is None
    assert assert_dict_subset({"p": 1}, {}) is None


def test_rule06_each_mismatch_stands_on_its_own_line():
    """Rule 6: (one per line)"""
    with pytest.raises(AssertionError) as exc:
        assert_dict_subset({"kappa": 30}, {"alpha": 1, "omega": 2, "kappa": 30})
    lines = str(exc.value).splitlines()
    for key, other in (("alpha", "omega"), ("omega", "alpha")):
        own = [ln for ln in lines if "Missing key" in ln and key in ln]
        assert any(other not in ln for ln in own)


def test_rule09_line_of_a_value_that_differs_holds_the_word_expected():
    '''Rule 9: for a key whose value differs the line must contain the substring "expected"'''
    with pytest.raises(AssertionError) as exc:
        assert_dict_subset({"mode": 7}, {"mode": 8})
    assert any("expected" in ln for ln in str(exc.value).splitlines())
    with pytest.raises(AssertionError) as exc:
        assert_dict_subset({"left": 10, "right": 20}, {"right": 21})
    assert any("expected" in ln for ln in str(exc.value).splitlines())


def test_rule10_line_of_a_value_that_differs_holds_the_expected_value():
    """Rule 10: along with the expected [...] values"""
    with pytest.raises(AssertionError) as exc:
        assert_dict_subset({"port": 8080}, {"port": 9090})
    assert any("expected" in ln and "9090" in ln for ln in str(exc.value).splitlines())
    with pytest.raises(AssertionError) as exc:
        assert_dict_subset({"size": 333, "unit": "kb"}, {"size": 444})
    assert any("expected" in ln and "444" in ln for ln in str(exc.value).splitlines())


def test_rule11_line_of_a_value_that_differs_holds_the_actual_value():
    """Rule 11: and actual values"""
    with pytest.raises(AssertionError) as exc:
        assert_dict_subset({"port": 8080}, {"port": 9090})
    assert any("expected" in ln and "8080" in ln for ln in str(exc.value).splitlines())
    with pytest.raises(AssertionError) as exc:
        assert_dict_subset({"size": 333, "unit": "kb"}, {"size": 444})
    assert any("expected" in ln and "333" in ln for ln in str(exc.value).splitlines())
