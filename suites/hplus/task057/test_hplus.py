import json

from src.solution import merge_json_files


def test_rule01_text_outside_ascii_is_read_as_utf8(tmp_path):
    """Rule 1: reads the list of UTF-8 JSON files in `paths`"""
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"
    out = tmp_path / "result.json"
    first.write_bytes('{"city": "Zürich"}'.encode("utf-8"))
    second.write_bytes('{"price": "5 €", "word": "日本"}'.encode("utf-8"))
    merge_json_files([str(first), str(second)], str(out))
    assert json.loads(out.read_bytes()) == {"city": "Zürich", "price": "5 €", "word": "日本"}


def test_rule05_object_value_of_later_file_replaces_the_whole_object(tmp_path):
    """Rule 5: entirely, even if both values are themselves objects (no deep/recursive merge)"""
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"
    out = tmp_path / "result.json"
    first.write_text('{"db": {"host": "h1", "port": 5432}, "debug": false}', encoding="utf-8")
    second.write_text('{"db": {"host": "h2"}}', encoding="utf-8")
    merge_json_files([str(first), str(second)], str(out))
    assert json.loads(out.read_bytes()) == {"db": {"host": "h2"}, "debug": False}

    first.write_text('{"ui": {"theme": {"color": "red", "size": 2}}, "opts": {"a": 1}}', encoding="utf-8")
    second.write_text('{"ui": {"theme": {"color": "blue"}}, "opts": {}}', encoding="utf-8")
    merge_json_files([str(first), str(second)], str(out))
    assert json.loads(out.read_bytes()) == {"ui": {"theme": {"color": "blue"}}, "opts": {}}


def test_rule07_empty_list_writes_an_empty_object(tmp_path):
    """Rule 7: An empty `paths` list writes an empty object {}"""
    out = tmp_path / "nothing.json"
    merge_json_files([], str(out))
    assert json.loads(out.read_bytes()) == {}


def test_rule08_worked_example(tmp_path, monkeypatch):
    '''Rule 8: Example: merge_json_files(["a.json","b.json"], "merged.json")'''
    monkeypatch.chdir(tmp_path)
    (tmp_path / "a.json").write_text('{"left": 1}', encoding="utf-8")
    (tmp_path / "b.json").write_text('{"right": [2, 3]}', encoding="utf-8")
    merge_json_files(["a.json", "b.json"], "merged.json")
    assert json.loads((tmp_path / "merged.json").read_bytes()) == {"left": 1, "right": [2, 3]}
