import pytest

from src.solution import File, Directory


def test_rule04_name_that_is_not_a_str_raises_value_error():
    """Rule 4: name must be a [...] str [...] otherwise raise ValueError"""
    for name in (42, None, b"data.bin"):
        with pytest.raises(ValueError):
            File(name, 1)


def test_rule05_empty_file_name_raises_value_error():
    """Rule 5: non-empty"""
    with pytest.raises(ValueError):
        File("", 7)


def test_rule06_file_name_with_a_slash_raises_value_error():
    """Rule 6: with no '/' character"""
    for name in ("docs/readme.md", "/", "tail/"):
        with pytest.raises(ValueError):
            File(name, 3)


def test_rule07_file_exposes_name_and_size():
    """Rule 7: File exposes attributes name and size"""
    f = File("report.pdf", 42)
    assert f.name == "report.pdf"
    assert f.size == 42
    g = File("empty.log", 0)
    assert g.name == "empty.log"
    assert g.size == 0


def test_rule09_directory_name_follows_the_file_name_rules():
    """Rule 9: Class Directory(name: str) is a container whose name follows the same rules as File.name"""
    for name in ("var/log", 12, None, ""):
        with pytest.raises(ValueError):
            Directory(name)


def test_rule14_child_with_an_existing_name_raises_value_error():
    """Rule 14: and raises ValueError if a child with the same name already exists in that directory"""
    home = Directory("home")
    home.add(Directory("logs"))
    home.add(File("notes.md", 4))
    with pytest.raises(ValueError):
        home.add(File("logs", 9))
    with pytest.raises(ValueError):
        home.add(Directory("notes.md"))
    with pytest.raises(ValueError):
        home.add(File("notes.md", 4))


def test_rule15_directory_total_size_sums_all_descendants():
    """Rule 15: Directory.total_size() -> int returns the sum of total_size() over all descendants (recursively)"""
    inner = Directory("inner")
    inner.add(File("c.dat", 7))
    middle = Directory("middle")
    middle.add(File("b.dat", 30))
    middle.add(inner)
    top = Directory("top")
    top.add(middle)
    top.add(File("a.dat", 200))
    top.add(Directory("void"))
    assert inner.total_size() == 7
    assert middle.total_size() == 37
    assert top.total_size() == 237


def test_rule16_count_files_counts_the_whole_subtree():
    """Rule 16: Directory.count_files() -> int returns the number of File leaves in the whole subtree"""
    inner = Directory("inner")
    inner.add(File("c.dat", 7))
    inner.add(File("d.dat", 1))
    middle = Directory("middle")
    middle.add(inner)
    middle.add(File("b.dat", 30))
    top = Directory("top")
    top.add(File("a.dat", 200))
    top.add(middle)
    assert inner.count_files() == 2
    assert middle.count_files() == 3
    assert top.count_files() == 4


def test_rule19_path_of_a_nested_file_is_joined_by_slashes():
    """Rule 19: returns the '/'-joined path"""
    util = Directory("util")
    util.add(File("io.py", 2))
    core = Directory("core")
    core.add(util)
    pkg = Directory("pkg")
    pkg.add(core)
    assert core.list_paths() == ["util/io.py"]
    assert pkg.list_paths() == ["core/util/io.py"]


def test_rule20_files_of_the_whole_subtree_are_listed():
    """Rule 20: of every File leaf in the subtree"""
    deeper = Directory("deeper")
    deeper.add(File("three.c", 3))
    deep = Directory("deep")
    deep.add(File("two.c", 2))
    deep.add(deeper)
    lib = Directory("lib")
    lib.add(File("one.c", 1))
    lib.add(deep)
    assert sorted(lib.list_paths()) == ["deep/deeper/three.c", "deep/two.c", "one.c"]


def test_rule21_paths_do_not_start_with_the_directory_s_own_name():
    """Rule 21: relative to (and excluding) this directory's own name"""
    cfg = Directory("cfg")
    cfg.add(File("app.ini", 1))
    assert cfg.list_paths() == ["app.ini"]
    env = Directory("env")
    env.add(cfg)
    assert env.list_paths() == ["cfg/app.ini"]


def test_rule22_paths_are_sorted_lexicographically():
    """Rule 22: sorted lexicographically"""
    flat = Directory("bin")
    for name in ("pear", "apple10", "fig", "apple2"):
        flat.add(File(name, 1))
    assert flat.list_paths() == ["apple10", "apple2", "fig", "pear"]
    k = Directory("k")
    k.add(File("b.txt", 1))
    k.add(File("a.txt", 1))
    top = Directory("top")
    top.add(File("m.txt", 1))
    top.add(k)
    assert top.list_paths() == ["k/a.txt", "k/b.txt", "m.txt"]


def test_rule23_worked_example():
    """Rule 23: For example: root = Directory('root'); root.add(File('a.txt', 10)).add(Directory('sub').add(File('b.txt', 5))); root.total_size() == 15; root.count_files() == 2; root.list_paths() == ['a.txt', 'sub/b.txt']"""
    root = Directory('root')
    root.add(File('a.txt', 10)).add(Directory('sub').add(File('b.txt', 5)))
    assert root.total_size() == 15
    assert root.count_files() == 2
    assert root.list_paths() == ['a.txt', 'sub/b.txt']
