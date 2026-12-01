# task227: Inverted Index Search

## Description

InvertedIndex() is an in-memory inverted index over integer document ids. Tokenization lowercases the text and takes every maximal run of the characters a to z and 0 to 9 as one token, so 'CAT, sat!' gives ['cat', 'sat'] and every other character is a separator. add(doc_id: int, text: str) -> None indexes the document; adding a doc_id that is already present replaces its old content completely, so tokens that were only in the old text no longer match it. remove(doc_id: int) -> None removes the document and raises KeyError when the doc_id is not present. search(query: str) -> list[int] tokenizes the query the same way, treats repeated query tokens as one term, and returns the ids of documents that contain every query term; the result is sorted by score descending, where the score is the sum over the distinct query terms of the number of times the term occurs in the document, and ties are broken by doc_id ascending. A query with no tokens returns []. term_frequency(term: str) -> int returns the number of documents that contain the term after lowercasing it, and 0 for an unknown term. Example: idx = InvertedIndex(); idx.add(1, 'The cat sat'); idx.add(2, 'cat cat dog'); idx.add(3, 'dog'); idx.search('cat') returns [2, 1]; idx.search('cat dog') returns [2]; idx.search('CAT, sat!') returns [1]; idx.term_frequency('cat') returns 2; idx.remove(3); idx.search('dog') returns [2].

## Reference solution (src/solution.py)

```python
import re

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokens(text):
    return _TOKEN_RE.findall(text.lower())


class InvertedIndex:
    def __init__(self):
        self._docs = {}
        self._postings = {}

    def add(self, doc_id, text):
        if doc_id in self._docs:
            self.remove(doc_id)
        counts = {}
        for token in _tokens(text):
            counts[token] = counts.get(token, 0) + 1
        self._docs[doc_id] = counts
        for token, count in counts.items():
            self._postings.setdefault(token, {})[doc_id] = count

    def remove(self, doc_id):
        if doc_id not in self._docs:
            raise KeyError(doc_id)
        for token in self._docs.pop(doc_id):
            posting = self._postings[token]
            del posting[doc_id]
            if not posting:
                del self._postings[token]

    def search(self, query):
        terms = sorted(set(_tokens(query)))
        if not terms:
            return []
        candidates = None
        for term in terms:
            posting = self._postings.get(term, {})
            ids = set(posting)
            candidates = ids if candidates is None else candidates & ids
            if not candidates:
                return []
        scores = {
            doc_id: sum(self._postings[term][doc_id] for term in terms)
            for doc_id in candidates
        }
        return sorted(candidates, key=lambda doc_id: (-scores[doc_id], doc_id))

    def term_frequency(self, term):
        return len(self._postings.get(term.lower(), {}))
```

## Full test suite (tests/test_solution.py)

```python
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
```
