from src.solution import InvertedIndex


def test_rule03_digits_are_token_characters():
    """Rule 3: and 0 to 9"""
    idx = InvertedIndex()
    idx.add(1, "room 101 floor 7")
    idx.add(2, "room v2")
    idx.add(3, "room v")
    assert idx.search("101") == [1]
    assert idx.search("7") == [1]
    assert idx.search("v2") == [2]
    assert idx.search("v") == [3]


def test_rule04_other_characters_separate_tokens():
    """Rule 4: and every other character is a separator"""
    idx = InvertedIndex()
    idx.add(1, "red-green/blue")
    idx.add(2, "snake_case.py")
    idx.add(3, "don't")
    idx.add(4, "naïve")
    assert idx.search("green") == [1]
    assert idx.search("blue red") == [1]
    assert idx.search("redgreen") == []
    assert idx.search("snake") == [2]
    assert idx.search("py case") == [2]
    assert idx.search("don") == [3]
    assert idx.search("t") == [3]
    assert idx.search("na ve") == [4]


def test_rule05_add_returns_none():
    """Rule 5: add(doc_id: int, text: str) -> None"""
    idx = InvertedIndex()
    assert idx.add(4, "first text") is None
    assert idx.add(4, "second text") is None


def test_rule07_readding_a_doc_id_replaces_its_old_content():
    """Rule 7: adding a doc_id that is already present replaces its old content completely, so tokens that were only in the old text no longer match it"""
    idx = InvertedIndex()
    idx.add(8, "river stone moss")
    idx.add(3, "river")
    idx.add(8, "stone cloud")
    assert idx.search("moss") == []
    assert idx.search("river") == [3]
    assert idx.search("stone") == [8]
    assert idx.search("cloud") == [8]


def test_rule08_remove_returns_none():
    """Rule 8: remove(doc_id: int) -> None"""
    idx = InvertedIndex()
    idx.add(1, "one")
    idx.add(2, "two")
    assert idx.remove(2) is None
    assert idx.remove(1) is None


def test_rule13_repeated_query_tokens_are_one_term():
    """Rule 13: treats repeated query tokens as one term"""
    idx = InvertedIndex()
    idx.add(1, "tea tea milk")
    idx.add(2, "tea milk milk milk")
    assert idx.search("tea milk") == [2, 1]
    assert idx.search("tea tea tea milk") == [2, 1]
    assert idx.search("Tea, TEA! milk") == [2, 1]


def test_rule17_score_is_the_sum_over_the_query_terms():
    """Rule 17: where the score is the sum over the distinct query terms"""
    idx = InvertedIndex()
    idx.add(1, "red red red blue")
    idx.add(2, "blue blue red")
    idx.add(3, "red red blue blue blue")
    idx.add(4, "red red red red red blue")
    assert idx.search("red blue") == [4, 3, 1, 2]
    assert idx.search("blue red") == [4, 3, 1, 2]


def test_rule21_term_frequency_lowercases_the_term():
    """Rule 21: after lowercasing it"""
    idx = InvertedIndex()
    idx.add(1, "Green tea")
    idx.add(2, "green GREEN leaf")
    idx.add(3, "leaf")
    assert idx.term_frequency("GREEN") == 2
    assert idx.term_frequency("Leaf") == 2
    assert idx.term_frequency("tEa") == 1
