import pytest

from src.solution import split_sentences


def test_rule06_run_without_whitespace_after_it_does_not_end_a_sentence():
    """Rule 6: when that run is followed by at least one whitespace character"""
    assert split_sentences("Open notes.Txt first. Then stop.") == ["Open notes.Txt first.", "Then stop."]
    assert split_sentences("Use v.2 now. Ok.") == ["Use v.2 now.", "Ok."]
    assert split_sentences("Why?Because it works. Fine.") == ["Why?Because it works.", "Fine."]


def test_rule10_other_character_after_the_whitespace_does_not_end_a_sentence():
    """Rule 10: and then either the end of the text, an uppercase letter, a digit, or an opening quote or parenthesis"""
    assert split_sentences("We met at noon. then we left. Bye.") == ["We met at noon. then we left.", "Bye."]
    assert split_sentences("Stop! or else. Go.") == ["Stop! or else.", "Go."]
    assert split_sentences("Is it so? - Maybe. Yes.") == ["Is it so? - Maybe.", "Yes."]


def test_rule17_whitespace_runs_inside_a_sentence_become_single_spaces():
    """Rule 17: and its internal whitespace runs are collapsed to single spaces"""
    assert split_sentences("The  quick \t fox ran. It\n\nstopped   here.") == ["The quick fox ran.", "It stopped here."]
    assert split_sentences("no   end \n mark") == ["no end mark"]


def test_rule21_input_that_is_not_a_str_raises_type_error():
    """Rule 21: Non-str input raises TypeError"""
    for bad in (["One. Two."], ("One.", "Two."), 42, b"One. Two."):
        with pytest.raises(TypeError):
            split_sentences(bad)
