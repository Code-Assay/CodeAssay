import os
import re

import pytest

from src.solution import Workspace


def test_directory_name_and_location(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        assert os.path.dirname(ws.path) == str(tmp_path)
        assert re.fullmatch(r"ws-[0-9a-f]{8}", os.path.basename(ws.path))
        assert os.path.isabs(ws.path)


def test_keep_flag_retains_directory_and_records_it(tmp_path):
    before = list(Workspace.kept)
    with Workspace(str(tmp_path), keep=True) as ws:
        ws.write("x.txt", "1")
        path = ws.path
    assert os.path.isfile(os.path.join(path, "x.txt"))
    assert Workspace.kept == before + [path]


def test_escape_attempts_are_refused(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        for rel in ("../evil.txt", "a/../../evil.txt", "/tmp/evil.txt", os.path.abspath("x")):
            with pytest.raises(ValueError):
                ws.write(rel, "x")
            with pytest.raises(ValueError):
                ws.read(rel)
        assert ws.listing() == []
    assert not os.path.exists(os.path.join(str(tmp_path), "evil.txt"))


def test_use_outside_block_raises(tmp_path):
    ws = Workspace(str(tmp_path))
    with pytest.raises(RuntimeError):
        ws.write("a.txt", "x")
    with ws:
        ws.write("a.txt", "x")
    with pytest.raises(RuntimeError):
        ws.read("a.txt")
    with pytest.raises(RuntimeError):
        ws.listing()


def test_two_workspaces_do_not_share_a_directory(tmp_path):
    with Workspace(str(tmp_path)) as one, Workspace(str(tmp_path)) as two:
        assert one.path != two.path
        one.write("f.txt", "1")
        assert two.listing() == []


def test_unicode_round_trip(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        ws.write("u.txt", "héllo ✓")
        assert ws.read("u.txt") == "héllo ✓"
