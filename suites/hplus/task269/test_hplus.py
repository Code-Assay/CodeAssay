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


def test_rule04_root_is_normalized_before_the_basename_is_taken(tmp_path):
    """Rule 4: os.path.normpath(root)"""
    d = tmp_path / "pkg"
    make(d, "sub/a.txt")
    assert render_tree(os.path.join(str(d), "")).split("\n")[0] == "pkg"
    assert render_tree(os.path.join(str(d), ".")).split("\n")[0] == "pkg"
    assert render_tree(os.path.join(str(d), "sub", "..")).split("\n")[0] == "pkg"


def test_rule07_names_are_sorted_without_regard_to_case(tmp_path):
    """Rule 7: name.lower()"""
    d = tmp_path / "mix"
    make(d, "Zeta/", "alpha/", "banana.txt", "Cherry.txt", "apple.txt")
    expected = "\n".join([
        "mix",
        "├── alpha/",
        "├── Zeta/",
        "├── apple.txt",
        "├── banana.txt",
        "└── Cherry.txt",
    ])
    assert render_tree(str(d)) == expected


def test_rule10_link_to_a_directory_is_listed_with_the_files(tmp_path):
    """Rule 10: it is grouped with the files"""
    target = tmp_path / "store"
    make(target, "inner.txt")
    d = tmp_path / "box"
    make(d, "m/", "a.txt")
    os.symlink(str(target), str(d / "b"))
    assert render_tree(str(d)) == f"box\n├── m/\n├── a.txt\n└── b -> {target}"


def test_rule14_show_hidden_lists_dot_entries(tmp_path):
    """Rule 14: unless show_hidden is True"""
    d = tmp_path / "w"
    make(d, ".cache/data.bin", ".profile", "notes.md", "lib/.keep")
    expected = "\n".join([
        "w",
        "├── .cache/",
        "│   └── data.bin",
        "├── lib/",
        "│   └── .keep",
        "├── .profile",
        "└── notes.md",
    ])
    assert render_tree(str(d), show_hidden=True) == expected
    assert count_entries(str(d), show_hidden=True) == (2, 4)


def test_rule20_max_depth_zero_gives_the_root_line_only(tmp_path):
    """Rule 20: 0 shows only the root line"""
    d = tmp_path / "zero"
    make(d, "x.txt", "sub/y.txt", "sub/deep/z.txt")
    assert render_tree(str(d), max_depth=0) == "zero"
    assert render_tree(str(d), max_depth=0, show_hidden=True) == "zero"
    assert count_entries(str(d), max_depth=0) == (0, 0)


def test_rule22_negative_max_depth_raises_value_error(tmp_path):
    """Rule 22: a negative value raises ValueError"""
    d = tmp_path / "neg"
    make(d, "x.txt", "sub/y.txt")
    with pytest.raises(ValueError):
        render_tree(str(d), max_depth=-3)
    with pytest.raises(ValueError):
        render_tree(str(d), max_depth=-100, show_hidden=True)
