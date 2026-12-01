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
