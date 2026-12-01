import pytest

from src.solution import InvertedIndex


def build(docs):
    idx = InvertedIndex()
    for doc_id, text in docs.items():
        idx.add(doc_id, text)
    return idx


def test_worked_example():
    idx = InvertedIndex()
    idx.add(1, "The cat sat")
    idx.add(2, "cat cat dog")
    idx.add(3, "dog")
    assert idx.search("cat") == [2, 1]
    assert idx.search("cat dog") == [2]
    assert idx.search("CAT, sat!") == [1]
    assert idx.term_frequency("cat") == 2
    idx.remove(3)
    assert idx.search("dog") == [2]


def test_ranking_by_occurrences_then_doc_id():
    idx = build({5: "apple pie", 2: "apple apple apple", 9: "apple apple", 1: "pear"})
    assert idx.search("apple") == [2, 9, 5]
    assert idx.search("apple pie") == [5]


def test_empty_and_separator_only_queries_return_empty():
    idx = build({1: "some text"})
    assert idx.search("") == []
    assert idx.search("   ") == []
    assert idx.search("!!! ,,, ...") == []


def test_readding_replaces_old_content():
    idx = build({1: "alpha beta", 2: "alpha"})
    idx.add(1, "gamma")
    assert idx.search("beta") == []
    assert idx.search("alpha") == [2]
    assert idx.search("gamma") == [1]
    assert idx.term_frequency("alpha") == 1


def test_remove_unknown_raises_key_error():
    idx = build({1: "x"})
    with pytest.raises(KeyError):
        idx.remove(2)
    assert idx.search("x") == [1]


def test_remove_twice_raises_key_error():
    idx = build({1: "x y", 2: "y"})
    idx.remove(1)
    with pytest.raises(KeyError):
        idx.remove(1)
    assert idx.search("y") == [2]
    assert idx.term_frequency("x") == 0


def test_unknown_term_gives_empty_result_and_zero_frequency():
    idx = build({1: "hello world"})
    assert idx.search("missing") == []
    assert idx.search("hello missing") == []
    assert idx.term_frequency("missing") == 0


def test_tokenization_handles_case_digits_and_punctuation():
    idx = build({1: "Item42 costs $5.00, really!", 2: "item42"})
    assert idx.search("ITEM42") == [1, 2]
    assert idx.search("5") == [1]
    assert idx.search("00") == [1]
    assert idx.search("costs$really") == [1]
    assert idx.term_frequency("Item42") == 2


def test_score_sums_over_distinct_terms_with_tie_by_id():
    idx = build({3: "a b", 1: "a a", 2: "b b a"})
    assert idx.search("a b") == [2, 3]
    assert idx.search("a") == [1, 2, 3]


def test_term_frequency_tracks_removals():
    idx = build({1: "dog", 2: "dog cat", 3: "dog"})
    assert idx.term_frequency("dog") == 3
    idx.remove(2)
    assert idx.term_frequency("dog") == 2
    assert idx.term_frequency("cat") == 0


def test_empty_index_and_single_document():
    idx = InvertedIndex()
    assert idx.search("anything") == []
    assert idx.term_frequency("anything") == 0
    idx.add(7, "lonely")
    assert idx.search("lonely") == [7]
    assert idx.term_frequency("lonely") == 1


def test_repeated_query_tokens_count_once():
    idx = build({1: "x x x", 2: "x y y"})
    assert idx.search("x x x") == [1, 2]
    assert idx.search("x y y") == [2]
    assert idx.search("y x") == [2]
