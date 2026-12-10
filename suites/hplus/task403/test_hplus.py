import os
import re

import pytest

from src.solution import Workspace


def test_rule04_name_ends_with_eight_hex_characters(tmp_path):
    """Rule 4: <8 hex chars> chosen with secrets.token_hex(4)"""
    for _ in range(3):
        with Workspace(str(tmp_path)) as ws:
            _, _, chars = os.path.basename(ws.path).partition("-")
            assert re.fullmatch(r"[0-9a-f]{8}", chars)


def test_rule06_path_is_absolute_for_a_relative_root(tmp_path, monkeypatch):
    """Rule 6: stores its absolute path in the attribute path"""
    (tmp_path / "base").mkdir()
    monkeypatch.chdir(tmp_path)
    with Workspace("base") as ws:
        assert os.path.isabs(ws.path)
    with Workspace(".") as ws:
        assert os.path.isabs(ws.path)


def test_rule10_written_file_holds_utf8_bytes(tmp_path):
    """Rule 10: writes text as UTF-8"""
    text = "naïve café ✓ 東京"
    with Workspace(str(tmp_path)) as ws:
        ws.write("n.txt", text)
        with open(os.path.join(ws.path, "n.txt"), "rb") as fh:
            assert fh.read() == text.encode("utf-8")


def test_rule14_absolute_rel_inside_the_workspace_is_refused(tmp_path):
    """Rule 14: Both refuse a rel that is absolute [...] raising ValueError"""
    with Workspace(str(tmp_path)) as ws:
        ws.write("in.txt", "x")
        with pytest.raises(ValueError):
            ws.read(os.path.join(ws.path, "in.txt"))
        with pytest.raises(ValueError):
            ws.write(os.path.join(ws.path, "new.txt"), "y")


def test_rule17_write_and_read_outside_the_block_raise_runtime_error(tmp_path):
    """Rule 17: and raise RuntimeError when used outside the with block"""
    ws = Workspace(str(tmp_path))
    with pytest.raises(RuntimeError):
        ws.read("early.txt")
    with pytest.raises(RuntimeError):
        ws.write("early.txt", "x")
    with ws:
        ws.write("d/late.txt", "x")
    with pytest.raises(RuntimeError):
        ws.write("d/late.txt", "y")
    with pytest.raises(RuntimeError):
        ws.read("d/late.txt")
    kept = Workspace(str(tmp_path), keep=True)
    with kept:
        kept.write("k.txt", "x")
    with pytest.raises(RuntimeError):
        kept.read("k.txt")
    with pytest.raises(RuntimeError):
        kept.write("k.txt", "y")


def test_rule23_keep_true_leaves_the_directory_in_place(tmp_path):
    """Rule 23: except when keep is True [...] in which case the directory is left in place"""
    with Workspace(str(tmp_path), keep=True) as ws:
        ws.write("d/kept.txt", "still here")
        path = ws.path
    assert os.path.isdir(path)
    assert os.path.isfile(os.path.join(path, "d", "kept.txt"))
