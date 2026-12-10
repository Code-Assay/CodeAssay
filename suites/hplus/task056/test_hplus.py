import pytest

from src.solution import parse_config


def test_rule02_comment_lines_with_equals_sign_are_ignored(tmp_path):
    """Rule 2: ignores # comments"""
    f = tmp_path / "server.ini"
    f.write_text("[srv]\n# port=1\nhost=h\n#debug=true\n")
    assert parse_config(str(f)) == {"srv": {"host": "h"}}
    g = tmp_path / "two.ini"
    g.write_text("[one]\nk=v\n#k=other\n[two]\n# note=none\nz=9\n")
    assert parse_config(str(g)) == {"one": {"k": "v"}, "two": {"z": "9"}}


def test_rule04_section_named_twice_raises_value_error(tmp_path):
    """Rule 4: Raises ValueError on duplicate sections"""
    f = tmp_path / "dup.ini"
    f.write_text("[alpha]\na=1\n[beta]\nb=2\n[alpha]\nc=3\n")
    with pytest.raises(ValueError):
        parse_config(str(f))
    g = tmp_path / "dup_empty.ini"
    g.write_text("[x]\n[x]\n")
    with pytest.raises(ValueError):
        parse_config(str(g))


def test_rule06_worked_example(tmp_path, monkeypatch):
    """Rule 6: Example: parse_config("app.ini") -> {"database": {"host": "localhost"}}"""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "app.ini").write_text("[database]\nhost=localhost\n")
    assert parse_config("app.ini") == {"database": {"host": "localhost"}}
