import os

import pytest

from src.solution import count_entries, render_tree


def make(root, *rels):
    for rel in rels:
        p = root / rel
        if rel.endswith("/"):
            p.mkdir(parents=True, exist_ok=True)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x")


def test_flat_directory_sorted_case_insensitively(tmp_path):
    d = tmp_path / "flat"
    make(d, "b.txt", "A.txt", "c.txt")
    assert render_tree(str(d)) == "flat\n├── A.txt\n├── b.txt\n└── c.txt"
    assert count_entries(str(d)) == (0, 3)


def test_negative_max_depth_raises(tmp_path):
    with pytest.raises(ValueError):
        render_tree(str(tmp_path), max_depth=-1)


def test_max_depth_zero_and_one(tmp_path):
    d = tmp_path / "r"
    make(d, "a/b/c.txt", "f.txt")
    assert render_tree(str(d), max_depth=0) == "r"
    assert count_entries(str(d), max_depth=0) == (0, 0)
    assert render_tree(str(d), max_depth=1) == "r\n├── a/\n└── f.txt"
    assert count_entries(str(d), max_depth=1) == (1, 1)


def test_hidden_entries_omitted_unless_requested(tmp_path):
    d = tmp_path / "h"
    make(d, ".hidden/secret.txt", ".env", "a.txt")
    assert render_tree(str(d)) == "h\n└── a.txt"
    assert count_entries(str(d)) == (0, 1)
    assert render_tree(str(d), show_hidden=True) == "h\n├── .hidden/\n│   └── secret.txt\n├── .env\n└── a.txt"
    assert count_entries(str(d), show_hidden=True) == (1, 3)


def test_count_entries_nested(tmp_path):
    d = tmp_path / "n"
    make(d, "a/b/c/d.txt", "a/b/e.txt", "a/f.txt", "g/", "h.txt")
    assert count_entries(str(d)) == (4, 4)
    assert count_entries(str(d), max_depth=2) == (3, 2)


def test_directories_before_files_and_count_rejects_negative_depth(tmp_path):
    d = tmp_path / "o"
    make(d, "zdir/", "afile.txt", "Bdir/", "cfile.txt")
    assert render_tree(str(d)) == "o\n├── Bdir/\n├── zdir/\n├── afile.txt\n└── cfile.txt"
    with pytest.raises(ValueError):
        count_entries(str(d), max_depth=-2)
