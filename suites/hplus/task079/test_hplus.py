from src.solution import validate


def test_rule01_missing_required_key_is_reported():
    '''Rule 1: "required" (list of keys that must be present in data)'''
    assert validate({"name": "a"}, {"required": ["name", "age"], "types": {}})
    assert validate({}, {"required": ["id"], "types": {"id": "int"}})


def test_rule02_value_that_is_not_a_str_is_reported():
    '''Rule 2: The legal type_name values are exactly "str" [...] (mapping to the corresponding Python types)'''
    assert validate({"name": 42}, {"required": [], "types": {"name": "str"}})
    assert validate({"name": ["a"]}, {"required": ["name"], "types": {"name": "str"}})


def test_rule04_value_that_is_not_a_float_is_reported():
    '''Rule 4: The legal type_name values are exactly [...] "float" [...] (mapping to the corresponding Python types)'''
    assert validate({"ratio": "high"}, {"required": [], "types": {"ratio": "float"}})
    assert validate({"ratio": [0.5]}, {"required": ["ratio"], "types": {"ratio": "float"}})


def test_rule05_value_that_is_not_a_bool_is_reported():
    '''Rule 5: The legal type_name values are exactly [...] "bool" [...] (mapping to the corresponding Python types)'''
    assert validate({"flag": "yes"}, {"required": [], "types": {"flag": "bool"}})
    assert validate({"flag": [True]}, {"required": ["flag"], "types": {"flag": "bool"}})


def test_rule06_value_that_is_not_a_list_is_reported():
    '''Rule 6: The legal type_name values are exactly [...] "list" [...] (mapping to the corresponding Python types)'''
    assert validate({"tags": 7}, {"required": [], "types": {"tags": "list"}})
    assert validate({"tags": {"a": 1}}, {"required": ["tags"], "types": {"tags": "list"}})


def test_rule07_value_that_is_not_a_dict_is_reported():
    '''Rule 7: The legal type_name values are exactly [...] and "dict" (mapping to the corresponding Python types)'''
    assert validate({"meta": [1, 2]}, {"required": [], "types": {"meta": "dict"}})
    assert validate({"meta": 3.5}, {"required": ["meta"], "types": {"meta": "dict"}})


def test_rule09_unknown_type_names_are_ignored():
    '''Rule 9: unknown type_name values are ignored'''
    schema = {"required": ["id"], "types": {"id": "uuid", "when": "date"}}
    assert validate({"id": "abc", "when": 5}, schema) == []


def test_rule10_result_with_messages_is_a_list_of_strings():
    '''Rule 10: Returns a list of human-readable error messages'''
    for errors in (
        validate({}, {"required": ["k"], "types": {}}),
        validate({"n": "one"}, {"required": [], "types": {"n": "int"}}),
    ):
        assert isinstance(errors, list)
        assert all(isinstance(message, str) for message in errors)


def test_rule11_one_message_for_each_violation():
    '''Rule 11: one per violation'''
    schema = {"required": ["id", "name"], "types": {"age": "int", "tags": "list"}}
    assert len(validate({"name": "n", "age": "old", "tags": "x"}, schema)) == 3
    assert len(validate({"id": 1, "name": "n", "age": "old", "tags": []}, schema)) == 1
    assert len(validate({"p": 1}, {"required": ["a", "b", "c"], "types": {}})) == 3
