from src.solution import text_stats


def test_rule02_word_count_splits_at_any_whitespace():
    """Rule 2: word_count (int): number of whitespace-separated tokens (text.split())"""
    assert text_stats("alpha\tbeta\ngamma")["word_count"] == 3
    assert text_stats("  two   words  ")["word_count"] == 2


def test_rule05_exclamation_mark_separates_sentences():
    """Rule 5: splitting on runs of [...] !"""
    assert text_stats("Stop! Go on")["sentence_count"] == 2
    assert text_stats("Look out! It falls! Run")["sentence_count"] == 3


def test_rule09_average_is_rounded_to_two_decimals():
    """Rule 9: rounded to 2 decimal places"""
    assert text_stats("aa bbb ccc")["avg_word_length"] == 2.67
    assert text_stats("a bb c d e f")["avg_word_length"] == 1.17


def test_rule10_no_words_gives_average_zero():
    """Rule 10: 0.0 when there are no words"""
    assert text_stats("   ")["avg_word_length"] == 0.0
    assert text_stats("\n\t")["avg_word_length"] == 0.0
