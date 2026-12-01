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


def test_empty_and_separator_only_queries_return_empty():
    idx = build({1: "some text"})
    assert idx.search("") == []
    assert idx.search("   ") == []
    assert idx.search("!!! ,,, ...") == []


def test_remove_unknown_raises_key_error():
    idx = build({1: "x"})
    with pytest.raises(KeyError):
        idx.remove(2)
    assert idx.search("x") == [1]


def test_unknown_term_gives_empty_result_and_zero_frequency():
    idx = build({1: "hello world"})
    assert idx.search("missing") == []
    assert idx.search("hello missing") == []
    assert idx.term_frequency("missing") == 0


def test_score_sums_over_distinct_terms_with_tie_by_id():
    idx = build({3: "a b", 1: "a a", 2: "b b a"})
    assert idx.search("a b") == [2, 3]
    assert idx.search("a") == [1, 2, 3]


def test_empty_index_and_single_document():
    idx = InvertedIndex()
    assert idx.search("anything") == []
    assert idx.term_frequency("anything") == 0
    idx.add(7, "lonely")
    assert idx.search("lonely") == [7]
    assert idx.term_frequency("lonely") == 1
