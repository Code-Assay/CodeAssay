from src.solution import power_set


def test_rule02_result_is_a_list_of_frozensets():
    """Rule 2: as a list of frozensets"""
    for elements in ([4, 5], ["x"]):
        result = power_set(elements)
        assert isinstance(result, list)
        assert all(isinstance(subset, frozenset) for subset in result)


def test_rule06_subsets_of_one_size_are_ordered_by_their_elements():
    """Rule 6: then lexicographically by the [...] list of [...] the subset's elements"""
    assert power_set([2, 1]) == [frozenset(), frozenset({1}), frozenset({2}), frozenset({1, 2})]
    assert power_set(["pear", "fig", "apple"]) == [
        frozenset(),
        frozenset({"apple"}),
        frozenset({"fig"}),
        frozenset({"pear"}),
        frozenset({"apple", "fig"}),
        frozenset({"apple", "pear"}),
        frozenset({"fig", "pear"}),
        frozenset({"apple", "fig", "pear"}),
    ]


def test_rule07_elements_of_a_subset_are_sorted_ascending_before_the_comparison():
    """Rule 7: ascending-sorted"""
    result = power_set([5, 6, 7, 8])
    assert result[5:11] == [
        frozenset({5, 6}),
        frozenset({5, 7}),
        frozenset({5, 8}),
        frozenset({6, 7}),
        frozenset({6, 8}),
        frozenset({7, 8}),
    ]


def test_rule08_order_follows_the_string_representations():
    """Rule 8: of the string representations"""
    assert power_set([9, 10]) == [frozenset(), frozenset({10}), frozenset({9}), frozenset({9, 10})]
    assert power_set([3, 20, 100])[1:4] == [frozenset({100}), frozenset({20}), frozenset({3})]
