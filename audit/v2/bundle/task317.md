# task317: Undo Stack with Command Merging

## Description

Implement class TextBuffer, an editable text with undo and redo built from command objects. TextBuffer() starts empty; the property text -> str is the current content. insert(self, pos: int, text: str) -> None inserts text at index pos; delete(self, pos: int, length: int) -> None removes length characters starting at pos. pos and length must be int and not bool (TypeError); text must be str (TypeError); pos must satisfy 0 <= pos <= len(self.text), else IndexError; length must be >= 0, else ValueError; pos + length must be <= len(self.text), else IndexError. Inserting an empty string or deleting with length 0 changes nothing and records no command. Each other edit becomes a command with apply and revert and is pushed on the undo stack, and any new edit clears the redo stack. Merging rule: when the command on top of the undo stack is an insert command and the new insert has pos equal to that command's position plus the length of its text, the new text is appended to that command instead of pushing a new one, so one undo removes the whole run; the rule looks only at the top of the undo stack, so it also applies to an insert that is on top after an undo; a delete never merges and an insert never merges into a delete. undo(self) -> bool reverts the top command, moves it to the redo stack, and returns True, or returns False when the undo stack is empty; redo(self) -> bool re-applies the most recently undone command and returns True, or returns False when the redo stack is empty. Example: b = TextBuffer(); b.insert(0, 'ab'); b.insert(2, 'c'); b.text == 'abc'; b.undo() returns True and b.text == '' because the two inserts merged; b.redo() returns True and b.text == 'abc'.

## Reference solution (src/solution.py)

```python
class _Command:
    def __init__(self, pos: int, text: str, insert: bool) -> None:
        self.pos = pos
        self.text = text
        self.insert = insert

    def apply(self, content: str) -> str:
        if self.insert:
            return content[: self.pos] + self.text + content[self.pos :]
        return content[: self.pos] + content[self.pos + len(self.text) :]

    def revert(self, content: str) -> str:
        if self.insert:
            return content[: self.pos] + content[self.pos + len(self.text) :]
        return content[: self.pos] + self.text + content[self.pos :]


def _check_int(value: int, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be int")


class TextBuffer:
    def __init__(self) -> None:
        self._text = ""
        self._undo: list[_Command] = []
        self._redo: list[_Command] = []

    @property
    def text(self) -> str:
        return self._text

    def _check_pos(self, pos: int) -> None:
        _check_int(pos, "pos")
        if pos < 0 or pos > len(self._text):
            raise IndexError("pos out of range")

    def insert(self, pos: int, text: str) -> None:
        self._check_pos(pos)
        if not isinstance(text, str):
            raise TypeError("text must be str")
        if text == "":
            return
        top = self._undo[-1] if self._undo else None
        if top is not None and top.insert and pos == top.pos + len(top.text):
            top.text += text
        else:
            self._undo.append(_Command(pos, text, True))
        self._text = self._text[:pos] + text + self._text[pos:]
        self._redo.clear()

    def delete(self, pos: int, length: int) -> None:
        self._check_pos(pos)
        _check_int(length, "length")
        if length < 0:
            raise ValueError("length must be >= 0")
        if pos + length > len(self._text):
            raise IndexError("delete past end")
        if length == 0:
            return
        command = _Command(pos, self._text[pos : pos + length], False)
        self._undo.append(command)
        self._text = command.apply(self._text)
        self._redo.clear()

    def undo(self) -> bool:
        if not self._undo:
            return False
        command = self._undo.pop()
        self._text = command.revert(self._text)
        self._redo.append(command)
        return True

    def redo(self) -> bool:
        if not self._redo:
            return False
        command = self._redo.pop()
        self._text = command.apply(self._text)
        self._undo.append(command)
        return True
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import TextBuffer


def test_worked_example():
    b = TextBuffer()
    b.insert(0, "ab")
    b.insert(2, "c")
    assert b.text == "abc"
    assert b.undo() is True
    assert b.text == ""
    assert b.redo() is True
    assert b.text == "abc"


def test_non_adjacent_inserts_do_not_merge():
    b = TextBuffer()
    b.insert(0, "ab")
    b.insert(0, "x")
    assert b.text == "xab"
    assert b.undo() is True
    assert b.text == "ab"
    assert b.undo() is True
    assert b.text == ""


def test_undo_and_redo_on_empty_stacks_return_false():
    b = TextBuffer()
    assert b.undo() is False
    assert b.redo() is False
    assert b.text == ""


def test_position_out_of_range_raises_index_error():
    b = TextBuffer()
    with pytest.raises(IndexError):
        b.insert(1, "a")
    with pytest.raises(IndexError):
        b.insert(-1, "a")
    b.insert(0, "abc")
    with pytest.raises(IndexError):
        b.insert(4, "d")
    with pytest.raises(IndexError):
        b.delete(4, 0)
    assert b.text == "abc"


def test_deletes_never_merge():
    b = TextBuffer()
    b.insert(0, "abc")
    b.delete(0, 1)
    b.delete(0, 1)
    assert b.text == "c"
    assert b.undo() is True
    assert b.text == "bc"
    assert b.undo() is True
    assert b.text == "abc"
    b.insert(3, "d")
    assert b.text == "abcd"
    assert b.undo() is True
    assert b.text == ""


def test_delete_past_end_raises_index_error():
    b = TextBuffer()
    b.insert(0, "abc")
    with pytest.raises(IndexError):
        b.delete(0, 4)
    with pytest.raises(IndexError):
        b.delete(3, 1)
    with pytest.raises(IndexError):
        b.delete(2, 2)
    assert b.text == "abc"


def test_new_edit_after_undo_clears_redo():
    b = TextBuffer()
    b.insert(0, "a")
    b.delete(0, 1)
    assert b.undo() is True
    assert b.text == "a"
    b.insert(1, "z")
    assert b.text == "az"
    assert b.redo() is False
    assert b.text == "az"


def test_type_errors_for_text_and_positions():
    b = TextBuffer()
    with pytest.raises(TypeError):
        b.insert(0, 5)
    with pytest.raises(TypeError):
        b.insert("0", "a")
    with pytest.raises(TypeError):
        b.insert(True, "a")
    with pytest.raises(TypeError):
        b.delete(0, False)
    with pytest.raises(TypeError):
        b.delete(0.0, 0)
    assert b.text == ""


def test_negative_length_raises_value_error():
    b = TextBuffer()
    b.insert(0, "abc")
    with pytest.raises(ValueError):
        b.delete(1, -1)
    assert b.text == "abc"


def test_merge_boundary_one_before_end_does_not_merge():
    b = TextBuffer()
    b.insert(0, "ab")
    b.insert(2, "c")
    b.insert(3, "d")
    assert b.text == "abcd"
    assert b.undo() is True
    assert b.text == ""
    b.insert(0, "ab")
    b.insert(1, "c")
    assert b.text == "acb"
    assert b.undo() is True
    assert b.text == "ab"


def test_undo_redo_chain_is_consistent():
    b = TextBuffer()
    b.insert(0, "hello")
    b.delete(0, 1)
    b.insert(0, "J")
    assert b.text == "Jello"
    assert b.undo() and b.undo() and b.undo()
    assert b.text == ""
    assert b.undo() is False
    assert b.redo() and b.redo()
    assert b.text == "ello"
    assert b.redo() is True
    assert b.text == "Jello"
    assert b.redo() is False


def test_delete_to_exact_end_and_empty_edits_record_nothing():
    b = TextBuffer()
    b.insert(0, "abc")
    b.delete(1, 2)
    assert b.text == "a"
    b.insert(1, "")
    b.delete(0, 0)
    assert b.text == "a"
    assert b.undo() is True
    assert b.text == "abc"
    b.insert(0, "")
    assert b.redo() is True
    assert b.text == "a"
```
