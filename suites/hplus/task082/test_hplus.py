import pytest

from src.solution import write_config


def test_rule02_each_pair_has_a_line_of_its_own(tmp_path):
    '''Rule 2: followed by one "key=value" line per pair'''
    p = tmp_path / "server.ini"
    write_config(str(p), {"server": {"host": "example.org", "port": "8080", "mode": "fast"}})
    lines = p.read_text(encoding="utf-8").splitlines()
    assert "host=example.org" in lines
    assert "port=8080" in lines
    assert "mode=fast" in lines


def test_rule04_blank_line_stands_before_the_next_section(tmp_path):
    """Rule 4: then a blank line"""
    p = tmp_path / "three.ini"
    write_config(str(p), {"alpha": {"k": "1"}, "beta": {"m": "2"}, "gamma": {"n": "3"}})
    lines = p.read_text(encoding="utf-8").split("\n")
    headers = [i for i, line in enumerate(lines) if line in ("[alpha]", "[beta]", "[gamma]")]
    assert len(headers) == 3
    for i in headers[1:]:
        assert lines[i - 1] == ""
        assert lines[i - 2] in ("k=1", "m=2", "n=3")


def test_rule05_sections_keep_their_insertion_order(tmp_path):
    """Rule 5: Sections are written in insertion order"""
    p = tmp_path / "order.ini"
    write_config(str(p), {"zeta": {"a": "1"}, "alpha": {"b": "2"}, "mid": {"c": "3"}})
    content = p.read_text(encoding="utf-8")
    assert content.index("[zeta]") < content.index("[alpha]") < content.index("[mid]")


def test_rule07_carriage_return_in_a_value_raises_value_error(tmp_path):
    r"""Rule 7: Raises ValueError if any value contains a line break [...] or '\r')"""
    with pytest.raises(ValueError):
        write_config(str(tmp_path / "a.ini"), {"net": {"host": "example.org", "motd": "hello\rworld"}})
    with pytest.raises(ValueError):
        write_config(str(tmp_path / "b.ini"), {"first": {"x": "1"}, "second": {"eol": "tail\r"}})


def test_rule08_file_is_utf8_encoded(tmp_path):
    """Rule 8: The file is UTF-8 encoded"""
    p = tmp_path / "words.ini"
    write_config(str(p), {"words": {"greeting": "héllo", "city": "Zürich"}})
    data = p.read_bytes()
    assert "greeting=héllo".encode("utf-8") in data
    assert "city=Zürich".encode("utf-8") in data


def test_rule09_worked_example(tmp_path, monkeypatch):
    r'''Rule 9: Example: write_config("app.ini", {"db": {"host": "localhost"}}) writes "[db]\nhost=localhost\n"'''
    monkeypatch.chdir(tmp_path)
    write_config("app.ini", {"db": {"host": "localhost"}})
    content = (tmp_path / "app.ini").read_text(encoding="utf-8")
    # The example ends the file after the pair. The sentence about the sections
    # asks for a blank line after every section. Both files are accepted.
    assert content in ("[db]\nhost=localhost\n", "[db]\nhost=localhost\n\n")
