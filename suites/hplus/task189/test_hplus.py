from src.solution import find_duplicate_dict_keys


def test_rule03_same_key_in_two_dicts_is_no_duplicate():
    """Rule 3: inside that same dict"""
    assert find_duplicate_dict_keys("x = {'a': 1}\ny = {'a': 2}\n") == []
    assert find_duplicate_dict_keys("p = {7: 'u', 8: 'v'}\nq = {8: 'w', 9: 'z'}\n") == []
    assert find_duplicate_dict_keys("d = {'m': {'m': 1}}\n") == []


def test_rule06_bytes_keys_are_considered():
    """Rule 6: Only literal constant keys are considered (ast.Constant: [...] bytes"""
    assert find_duplicate_dict_keys("d = {b'k': 1, b'k': 2}\n") == [(1, b"k")]
    assert find_duplicate_dict_keys("x = 0\nd = {b'ab': 1, b'cd': 2, b'ab': 3}\n") == [(2, b"ab")]


def test_rule07_none_keys_are_considered():
    """Rule 7: Only literal constant keys are considered (ast.Constant: [...] None"""
    assert find_duplicate_dict_keys("cfg = {None: 'a', 'x': 1, None: 'b'}\n") == [(1, None)]


def test_rule08_true_and_false_keys_are_considered():
    """Rule 8: Only literal constant keys are considered (ast.Constant: [...] True, False)"""
    assert find_duplicate_dict_keys("d = {True: 'a', True: 'b'}\n") == [(1, True)]
    assert find_duplicate_dict_keys("x = 0\nd = {False: 1, 'n': 2, False: 3}\n") == [(2, False)]


def test_rule10_attribute_access_keys_are_ignored():
    """Rule 10: keys that are [...] attribute accesses [...] are ignored"""
    assert find_duplicate_dict_keys("d = {cfg.name: 1, cfg.name: 2}\n") == []
    assert find_duplicate_dict_keys("d = {a.b.c: 'x', a.b.c: 'y'}\n") == []


def test_rule11_call_keys_are_ignored():
    """Rule 11: keys that are [...] calls [...] are ignored"""
    assert find_duplicate_dict_keys("d = {make(): 1, make(): 2}\n") == []
    assert find_duplicate_dict_keys("d = {str(5): 'x', str(5): 'y'}\n") == []


def test_rule12_tuple_keys_are_ignored():
    """Rule 12: keys that are [...] tuples [...] are ignored"""
    assert find_duplicate_dict_keys("d = {(1, 2): 'a', (1, 2): 'b'}\n") == []
    assert find_duplicate_dict_keys("d = {('x',): 1, ('x',): 2}\n") == []


def test_rule13_other_computed_keys_are_ignored():
    """Rule 13: keys that are [...] any other computed expression are ignored"""
    assert find_duplicate_dict_keys("d = {1 + 1: 'a', 1 + 1: 'b'}\n") == []
    assert find_duplicate_dict_keys("d = {xs[0]: 1, xs[0]: 2}\n") == []


def test_rule14_unpacking_entries_are_skipped():
    """Rule 14: `**mapping` unpacking entries (whose key node is None) are skipped"""
    assert find_duplicate_dict_keys("m = {}\nd = {'x': 1, **m, 'x': 2}\n") == [(2, "x")]
    assert find_duplicate_dict_keys("d = {**a, **b}\n") == []


def test_rule15_keys_with_equal_values_written_in_two_ways():
    """Rule 15: Two keys are treated as duplicates only when their constant values are equal under Python `==`"""
    assert find_duplicate_dict_keys("d = {\"k\": 1, 'k': 2}\n") == [(1, "k")]
    assert find_duplicate_dict_keys("d = {10: 'a', 0xA: 'b'}\n") == [(1, 10)]


def test_rule16_equal_values_of_other_types_are_distinct():
    """Rule 16: AND have the same Python type, so within one dict the keys 1 (int), 1.0 (float), and True (bool) are all considered distinct and are NOT duplicates of each other"""
    assert find_duplicate_dict_keys("d = {0: 'a', False: 'b', 0.0: 'c'}\n") == []
    assert find_duplicate_dict_keys("d = {2: 'x', 2.0: 'y'}\n") == []
    assert find_duplicate_dict_keys("d = {1.0: 'x', True: 'y'}\n") == []


def test_rule20_line_of_the_dict_and_not_of_the_key():
    """Rule 20: of the enclosing dict display"""
    assert find_duplicate_dict_keys("x = 0\nd = {\n    'k': 1,\n    'k': 2,\n}\n") == [(2, "k")]
    src = "outer = {\n    'cfg': {'p': 1,\n            'p': 2},\n}\n"
    assert find_duplicate_dict_keys(src) == [(2, "p")]


def test_rule23_dict_inside_a_list():
    """Rule 23: Dicts nested inside [...] lists [...] are each analysed on their own"""
    assert find_duplicate_dict_keys("xs = [{'a': 1, 'a': 2}]\n") == [(1, "a")]
    src = "rows = [\n    {'id': 1, 'id': 2},\n    {'n': 0},\n]\n"
    assert find_duplicate_dict_keys(src) == [(2, "id")]


def test_rule24_dict_inside_a_function_body():
    """Rule 24: Dicts nested inside [...] function bodies [...] are each analysed on their own"""
    assert find_duplicate_dict_keys("def f():\n    return {'a': 1, 'a': 2}\n") == [(2, "a")]
    src = "def g(n):\n    if n:\n        opts = {1: 'x', 1: 'y'}\n    return n\n"
    assert find_duplicate_dict_keys(src) == [(3, 1)]


def test_rule25_dict_inside_a_comprehension():
    """Rule 25: Dicts nested inside [...] comprehensions are each analysed on their own"""
    assert find_duplicate_dict_keys("xs = [{'a': i, 'a': i + 1} for i in range(3)]\n") == [(1, "a")]
    assert find_duplicate_dict_keys("m = {k: {'q': 1, 'q': 2} for k in ks}\n") == [(1, "q")]


def test_rule27_dict_inside_a_comment_is_ignored():
    """Rule 27: Detection is by real parsing, so a dict written inside a [...] comment is ignored"""
    assert find_duplicate_dict_keys("x = 1  # {'a': 1, 'a': 2}\n") == []
    assert find_duplicate_dict_keys("# d = {'k': 1, 'k': 2}\ny = {'k': 3}\n") == []


def test_rule28_sorted_by_line_before_key():
    """Rule 28: The result is sorted [...] by (lineno"""
    assert find_duplicate_dict_keys("x = {'z': 1, 'z': 2}\ny = {'a': 1, 'a': 2}\n") == [(1, "z"), (2, "a")]
    src = "def f():\n    return {'m': 1, 'm': 2}\n\n\ny = {'b': 1, 'b': 2}\n"
    assert find_duplicate_dict_keys(src) == [(2, "m"), (5, "b")]


def test_rule30_entries_of_one_line_sorted_by_repr_of_key():
    """Rule 30: The result is sorted [...] by ([...] repr(key_value))"""
    assert find_duplicate_dict_keys("d = {'b': 1, 'b': 2, 'a': 3, 'a': 4}\n") == [(1, "a"), (1, "b")]
    src = "d = {2: 'x', 2: 'y', 'k': 0, 'k': 1, 10: 'p', 10: 'q'}\n"
    assert find_duplicate_dict_keys(src) == [(1, "k"), (1, 10), (1, 2)]
