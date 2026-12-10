from src.solution import top_k_words


def test_rule04_words_with_equal_counts_come_in_lexicographic_order():
    """Rule 4: ties broken by lexicographic asc."""
    assert top_k_words("pear apple fig", 3) == [("apple", 1), ("fig", 1), ("pear", 1)]
    assert top_k_words("delta delta charlie charlie alpha alpha bravo bravo", 4) == [
        ("alpha", 2),
        ("bravo", 2),
        ("charlie", 2),
        ("delta", 2),
    ]
