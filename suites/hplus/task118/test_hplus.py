from src.solution import flatten_dict


def test_rule02_keys_are_joined_by_the_given_sep():
    """Rule 2: with keys joined by sep"""
    assert flatten_dict({"k": {"m": 5}}, sep="__") == {"k__m": 5}
    assert flatten_dict({"x": {"y": {"z": 0}}, "w": 1}, sep="-") == {"x-y-z": 0, "w": 1}


def test_rule03_list_and_tuple_values_are_leaves():
    """Rule 3: A non-dict value [...] is treated as a leaf"""
    assert flatten_dict({"p": [1, 2], "q": {"r": (3, 4)}}) == {"p": [1, 2], "q.r": (3, 4)}
    assert flatten_dict({"m": {"n": [{"k": 1}]}}) == {"m.n": [{"k": 1}]}
