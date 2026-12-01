import pytest

from src.solution import assert_close, assert_equal


def message(fn, *args, **kwargs):
    with pytest.raises(AssertionError) as info:
        fn(*args, **kwargs)
    return str(info.value)


def test_equal_values_return_none():
    assert assert_equal(1, 1) is None
    assert assert_equal("x", "x", "msg") is None
    assert assert_close(1.0, 1.0 + 1e-12) is None


def test_diff_headers_and_context():
    lines = message(assert_equal, "one\ntwo\nthree", "one\n2\nthree").split("\n")
    assert lines[2].startswith("--- expected") and lines[3].startswith("+++ actual")
    assert " one" in lines and "-2" in lines and "+two" in lines and " three" in lines


def test_assert_close_errors():
    with pytest.raises(TypeError):
        assert_close("1", 1.0)
    with pytest.raises(TypeError):
        assert_close(True, 1.0)
    with pytest.raises(ValueError):
        assert_close(1.0, 1.0, rel=-1)


def test_assert_close_message_lines():
    lines = message(assert_close, 1.0, 1.5).split("\n")
    assert lines == ["expected: 1.5", "actual: 1.0", "difference: 0.5"]


def test_absolute_and_relative_tolerance_boundaries():
    assert assert_close(100.0, 100.0 + 1e-8, rel=1e-9, abs=1e-7) is None
    with pytest.raises(AssertionError):
        assert_close(100.0, 100.0 + 1e-6, rel=1e-9, abs=1e-7)
    assert assert_close(0.0, 1e-10, abs=1e-9) is None


def test_ints_accepted_by_assert_close():
    assert assert_close(3, 3) is None
    lines = message(assert_close, 3, 5).split("\n")
    assert lines[2] == "difference: 2"


def test_close_tolerance_defaults_and_validation():
    assert_close(1.0, 1.0 + 5e-10)
    with pytest.raises(AssertionError):
        assert_close(1.0, 1.0 + 1.5e-9)
    assert_close(2.0, 2.0, rel=0)
    with pytest.raises(ValueError):
        assert_close(1.0, 1.0, rel=-1)
    with pytest.raises(ValueError):
        assert_close(1.0, 1.0, abs=-1)
