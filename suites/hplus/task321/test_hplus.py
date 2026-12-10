import pytest

from src.solution import compute_count, lazy_property


def test_rule04_none_is_cached():
    """Rule 4: even when the cached value is None"""
    calls = []

    class Report:
        @lazy_property
        def summary(self):
            calls.append("summary")
            return None

    report = Report()
    assert report.summary is None
    assert report.summary is None
    assert report.summary is None
    assert calls == ["summary"]


def test_rule05_false_values_are_cached():
    """Rule 5: or another false value"""
    calls = []

    class Shelf:
        @lazy_property
        def zero(self):
            calls.append("zero")
            return 0

        @lazy_property
        def empty_text(self):
            calls.append("empty_text")
            return ""

        @lazy_property
        def empty_list(self):
            calls.append("empty_list")
            return []

        @lazy_property
        def no(self):
            calls.append("no")
            return False

    shelf = Shelf()
    for _ in range(3):
        assert shelf.zero == 0
        assert shelf.empty_text == ""
        assert shelf.empty_list == []
        assert shelf.no is False
    assert sorted(calls) == ["empty_list", "empty_text", "no", "zero"]


def test_rule07_assignment_raises_attribute_error():
    """Rule 7: Assigning to the attribute on an instance raises AttributeError"""

    class Box:
        @lazy_property
        def size(self):
            return 3

    box = Box()
    with pytest.raises(AttributeError):
        box.size = 7
    box.size
    with pytest.raises(AttributeError):
        box.size = 3
    with pytest.raises(AttributeError):
        setattr(box, "size", None)


def test_rule09_del_when_nothing_is_cached_raises_attribute_error():
    """Rule 9: del when nothing is cached raises AttributeError"""

    class Doc:
        @lazy_property
        def title(self):
            return "draft"

    doc = Doc()
    with pytest.raises(AttributeError):
        del doc.title
    doc.title
    del doc.title
    with pytest.raises(AttributeError):
        delattr(doc, "title")


def test_rule12_compute_count_returns_an_int():
    """Rule 12: compute_count(instance, name: str) -> int"""

    class Page:
        @lazy_property
        def words(self):
            return 120

    page = Page()
    assert isinstance(compute_count(page, "words"), int)
    page.words
    page.words
    assert isinstance(compute_count(page, "words"), int)


def test_rule15_a_call_that_raised_is_counted():
    """Rule 15: counting a call that raised"""

    class Sensor:
        @lazy_property
        def reading(self):
            raise KeyError("no reading")

        @lazy_property
        def ratio(self):
            return 1 / 0

    sensor = Sensor()
    for name in ("reading", "ratio"):
        try:
            getattr(sensor, name)
        except Exception:
            pass
        assert compute_count(sensor, name) == 1


def test_rule16_after_a_call_that_raised_the_next_read_calls_the_method_again():
    """Rule 16: (nothing is cached then, so the next read calls the method again)"""
    calls = []

    class Feed:
        @lazy_property
        def items(self):
            calls.append("items")
            if len(calls) < 3:
                raise OSError("not ready")
            return ["x", "y"]

    feed = Feed()
    for _ in range(2):
        try:
            feed.items
        except Exception:
            pass
    assert len(calls) == 2
    assert feed.items == ["x", "y"]
    assert len(calls) == 3
