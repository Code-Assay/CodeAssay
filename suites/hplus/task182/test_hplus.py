import pytest

from src.solution import Editor


def test_rule02_content_cannot_be_replaced_by_assignment():
    """Rule 2: It exposes a read-only property content -> str"""
    e = Editor()
    e.write("kept")
    try:
        e.content = "replaced"
    except Exception:
        pass
    assert e.content == "kept"


def test_rule04_write_rejects_values_that_are_not_str():
    """Rule 4: raises TypeError if text is not a str"""
    for bad in (None, 7.5, b"raw", ["a"]):
        with pytest.raises(TypeError):
            Editor().write(bad)


def test_rule08_state_gives_the_saved_content():
    """Rule 8: the Memento must expose the saved content only through a read-only property state -> str"""
    e = Editor()
    e.write("draft ")
    first = e.save()
    e.write("two")
    second = e.save()
    assert first.state == "draft "
    assert second.state == "draft two"


def test_rule12_content_after_undo_is_the_snapshot():
    """Rule 12: undo() restores the content to the [...] saved snapshot"""
    e = Editor()
    e.write("alpha")
    e.save()
    e.write(" beta")
    e.undo()
    assert e.content == "alpha"
    f = Editor()
    f.write("keep")
    f.save()
    f.clear()
    f.undo()
    assert f.content == "keep"


def test_rule16_undo_without_a_snapshot_raises_index_error():
    """Rule 16: raises IndexError if there is nothing to undo"""
    e = Editor()
    e.write("never saved")
    with pytest.raises(IndexError):
        e.undo()
    used = Editor()
    used.write("p")
    used.save()
    used.undo()
    with pytest.raises(IndexError):
        used.undo()


def test_rule17_restore_adds_nothing_to_the_undo_history():
    """Rule 17: restore() does not"""
    e = Editor()
    e.write("one")
    m1 = e.save()
    e.write("two")
    e.save()
    e.write("three")
    e.restore(m1)
    assert e.undo() == "onetwo"

    g = Editor()
    g.write("p")
    ma = g.save()
    g.write("q")
    mb = g.save()
    g.restore(mb)
    g.restore(ma)
    assert g.undo() == "pq"
    assert g.undo() == "p"
