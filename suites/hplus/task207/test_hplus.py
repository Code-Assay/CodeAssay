from src.solution import Contains, Equals, GreaterThan, HasKey


def test_rule04_or_holds_when_either_side_holds():
    """Rule 04: spec | other (either holds)"""
    spec = GreaterThan("qty", 10) | Equals("tag", "red")
    assert spec.is_satisfied_by({"qty": 11, "tag": "blue"})
    assert spec.is_satisfied_by({"qty": 3, "tag": "red"})
    assert spec.is_satisfied_by({"qty": 50, "tag": "red"})
    assert not spec.is_satisfied_by({"qty": 3, "tag": "blue"})


def test_rule09_contains_holds_when_the_substring_is_in_the_value():
    """Rule 09: Contains(field, substring), true when field is in item and substring in item[field]"""
    spec = Contains("title", "ark")
    assert spec.is_satisfied_by({"title": "dark matter"})
    assert spec.is_satisfied_by({"title": "aardvark"})
    assert spec.is_satisfied_by({"title": "ark"})
    assert not spec.is_satisfied_by({"title": "arc"})
    assert not spec.is_satisfied_by({"title": "ar k"})
    assert not Contains("title", "dark matter").is_satisfied_by({"title": "dark"})


def test_rule20_describe_of_contains():
    """Rule 20: Contains as field + ' contains ' + value"""
    assert Contains("title", "ark").describe() == 'title contains "ark"'
    assert Contains("path", "a b").describe() == 'path contains "a b"'


def test_rule23_describe_of_or():
    """Rule 23: an or as '(' + left + ' OR ' + right + ')'"""
    assert (HasKey("id") | Equals("kind", "book")).describe() == '(has id OR kind == "book")'
    nested = (GreaterThan("n", 2) | HasKey("m")) | Equals("k", 0)
    assert nested.describe() == "((n > 2 OR has m) OR k == 0)"
