from src.solution import expand_cases


def test_rule05_each_result_is_a_new_dict_object():
    """Rule 5: Each result is a fresh top-level dict"""
    base = {"host": "h", "port": 1}
    result = expand_cases(base, [{}, {}])
    assert result[0] is not base
    assert result[1] is not base
    assert result[0] is not result[1]
    empty = {}
    assert expand_cases(empty, [{}])[0] is not empty


def test_rule07_no_overrides_gives_an_empty_list():
    """Rule 7: an empty overrides list yields an empty list"""
    assert expand_cases({}, []) == []
    assert expand_cases({"cfg": {"x": 1}, "n": 0}, []) == []
