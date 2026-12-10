from src.solution import TextBuffer


def test_rule01_append_returns_none():
    """Rule 1: append(s: str) -> None"""
    b = TextBuffer()
    assert b.append("note") is None
    assert b.append("") is None


def test_rule11_worked_example():
    """Rule 11: Example: b = TextBuffer(); b.append('a'); b.append('b'); b.undo(); assert b.text == 'a'; b.redo(); assert b.text == 'ab'"""
    b = TextBuffer()
    b.append('a')
    b.append('b')
    b.undo()
    assert b.text == 'a'
    b.redo()
    assert b.text == 'ab'
