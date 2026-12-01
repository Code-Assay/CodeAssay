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


def test_example_from_description(tmp_path):
    proj = tmp_path / "proj"
    make(proj, "README.md", "src/main.py", "docs/", ".git/config")
    assert render_tree(str(proj)) == "proj\n├── docs/\n├── src/\n│   └── main.py\n└── README.md"
    assert count_entries(str(proj)) == (2, 2)


def test_empty_directory_is_only_root_line(tmp_path):
    d = tmp_path / "empty"
    d.mkdir()
    assert render_tree(str(d)) == "empty"
    assert count_entries(str(d)) == (0, 0)


def test_missing_root_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        render_tree(str(tmp_path / "nope"))
    with pytest.raises(FileNotFoundError):
        count_entries(str(tmp_path / "nope"))


def test_continuation_bars_for_nested_directories(tmp_path):
    d = tmp_path / "top"
    make(d, "a/x/1.txt", "a/y.txt", "b/z.txt", "end.txt")
    expected = "\n".join([
        "top",
        "├── a/",
        "│   ├── x/",
        "│   │   └── 1.txt",
        "│   └── y.txt",
        "├── b/",
        "│   └── z.txt",
        "└── end.txt",
    ])
    assert render_tree(str(d)) == expected
    assert count_entries(str(d)) == (3, 4)


def test_symlink_shown_with_arrow_and_not_followed(tmp_path):
    target = tmp_path / "target"
    make(target, "inner.txt")
    d = tmp_path / "s"
    make(d, "z.txt")
    os.symlink(str(target), str(d / "link"))
    assert render_tree(str(d)) == f"s\n├── link -> {target}\n└── z.txt"
    assert count_entries(str(d)) == (0, 2)


def test_max_depth_boundary_two_versus_three(tmp_path):
    d = tmp_path / "m"
    make(d, "a/b/c.txt")
    assert render_tree(str(d), max_depth=2) == "m\n└── a/\n    └── b/"
    assert render_tree(str(d), max_depth=3) == "m\n└── a/\n    └── b/\n        └── c.txt"
    assert render_tree(str(d), max_depth=None) == render_tree(str(d), max_depth=3)


def test_symlinked_directory_is_shown_as_link_and_not_followed(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    (real / "inner.txt").write_text("x")
    os.symlink(real, tmp_path / "alias")
    out = render_tree(str(tmp_path))
    assert "alias -> " in out
    assert out.count("inner.txt") == 1
    assert "alias/" not in out
