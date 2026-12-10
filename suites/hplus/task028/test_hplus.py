from src.solution import quicksort


def test_rule02_result_is_a_new_list():
    """Rule 2: returns a new [...] list"""
    single = [7]
    assert quicksort(single) is not single
    empty = []
    assert quicksort(empty) is not empty
    several = [2, 9, 4]
    assert quicksort(several) is not several
