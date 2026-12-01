import os
import re

import pytest

from src.solution import Workspace


def test_worked_example(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        full = ws.write("a/b.txt", "hi")
        assert full == os.path.join(ws.path, "a", "b.txt")
        assert ws.read("a/b.txt") == "hi"
        assert ws.listing() == ["a/b.txt"]
        path = ws.path
    assert not os.path.exists(path)


def test_missing_root_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        Workspace(str(tmp_path / "nope"))


def test_exception_keeps_directory_and_propagates(tmp_path):
    before = list(Workspace.kept)
    with pytest.raises(KeyError):
        with Workspace(str(tmp_path)) as ws:
            ws.write("x.txt", "1")
            path = ws.path
            raise KeyError("boom")
    assert os.path.isdir(path)
    assert Workspace.kept == before + [path]


def test_inside_paths_with_dot_segments_are_allowed(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        ws.write("a/../b.txt", "ok")
        assert ws.read("./b.txt") == "ok"
        assert ws.listing() == ["b.txt"]


def test_listing_is_sorted_and_recursive(tmp_path):
    with Workspace(str(tmp_path)) as ws:
        for rel in ("z.txt", "a/y.txt", "a/b/x.txt", "m.txt"):
            ws.write(rel, rel)
        assert ws.listing() == ["a/b/x.txt", "a/y.txt", "m.txt", "z.txt"]
        assert ws.read("a/b/x.txt") == "a/b/x.txt"


def test_collision_retries_until_a_free_name(tmp_path, monkeypatch):
    import secrets

    taken = "ws-00000000"
    os.mkdir(tmp_path / taken)
    values = iter(["00000000", "00000000", "0000abcd"])
    monkeypatch.setattr(secrets, "token_hex", lambda n: next(values))
    with Workspace(str(tmp_path)) as ws:
        assert os.path.basename(ws.path) == "ws-0000abcd"


def test_symlink_escape_and_sibling_prefix_are_refused(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "f.txt").write_text("secret", encoding="utf-8")
    with Workspace(str(tmp_path)) as ws:
        os.symlink(str(outside), os.path.join(ws.path, "link"))
        os.symlink(str(outside / "f.txt"), os.path.join(ws.path, "lf"))
        sibling = ws.path + "x"
        os.mkdir(sibling)
        for rel in ("link/f.txt", "link/new.txt", "lf", "../" + os.path.basename(sibling) + "/f.txt"):
            with pytest.raises(ValueError):
                ws.read(rel)
            with pytest.raises(ValueError):
                ws.write(rel, "x")
        assert (outside / "f.txt").read_text(encoding="utf-8") == "secret"
        assert os.listdir(sibling) == []
    assert sorted(os.listdir(outside)) == ["f.txt"]
