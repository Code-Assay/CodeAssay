from src.solution import debounce


def test_rule13_debounce_runs_with_the_stored_keyword_arguments():
    """Rule 13: and keyword arguments"""
    now = [0.0]
    seen = []

    @debounce(1.5, lambda: now[0])
    def record(label, scale=1, *, tag="none"):
        seen.append((label, scale, tag))
        return label * scale

    record("a", scale=2, tag="first")
    record("b", tag="second", scale=3)
    now[0] = 2.0
    assert record.flush() == "bbb"
    assert seen == [("b", 3, "second")]

    @debounce(0.5, lambda: now[0])
    def only_keywords(**options):
        return sorted(options.items())

    only_keywords(x=1, y=2)
    now[0] = 3.0
    assert only_keywords.flush() == [("x", 1), ("y", 2)]


def test_rule30_debounce_with_zero_seconds_runs_at_every_flush():
    """Rule 30: and every debounced flush runs"""
    now = [4.0]

    @debounce(0, lambda: now[0])
    def triple(x):
        return x * 3

    triple(2)
    assert triple.flush() == 6
    triple(5)
    assert triple.flush() == 15
    now[0] = 9.5
    triple(1)
    triple(7)
    assert triple.flush() == 21

    @debounce(0.0, lambda: now[0])
    def same(x):
        return x

    same("p")
    assert same.flush() == "p"
