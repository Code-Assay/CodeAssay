import pytest

from src.solution import InvertedIndex


def build(docs):
    idx = InvertedIndex()
    for doc_id, text in docs.items():
        idx.add(doc_id, text)
    return idx


def test_ranking_by_occurrences_then_doc_id():
    idx = build({5: "apple pie", 2: "apple apple apple", 9: "apple apple", 1: "pear"})
    assert idx.search("apple") == [2, 9, 5]
    assert idx.search("apple pie") == [5]


def test_readding_replaces_old_content():
    idx = build({1: "alpha beta", 2: "alpha"})
    idx.add(1, "gamma")
    assert idx.search("beta") == []
    assert idx.search("alpha") == [2]
    assert idx.search("gamma") == [1]
    assert idx.term_frequency("alpha") == 1


def test_remove_twice_raises_key_error():
    idx = build({1: "x y", 2: "y"})
    idx.remove(1)
    with pytest.raises(KeyError):
        idx.remove(1)
    assert idx.search("y") == [2]
    assert idx.term_frequency("x") == 0


def test_tokenization_handles_case_digits_and_punctuation():
    idx = build({1: "Item42 costs $5.00, really!", 2: "item42"})
    assert idx.search("ITEM42") == [1, 2]
    assert idx.search("5") == [1]
    assert idx.search("00") == [1]
    assert idx.search("costs$really") == [1]
    assert idx.term_frequency("Item42") == 2


def test_term_frequency_tracks_removals():
    idx = build({1: "dog", 2: "dog cat", 3: "dog"})
    assert idx.term_frequency("dog") == 3
    idx.remove(2)
    assert idx.term_frequency("dog") == 2
    assert idx.term_frequency("cat") == 0


def test_repeated_query_tokens_count_once():
    idx = build({1: "x x x", 2: "x y y"})
    assert idx.search("x x x") == [1, 2]
    assert idx.search("x y y") == [2]
    assert idx.search("y x") == [2]
