import pytest

from src.solution import decode_basic_auth, encode_basic_auth


def test_rule02_non_ascii_credentials_are_utf8_encoded():
    """Rule 2: UTF-8 encodes it"""
    assert encode_basic_auth("müller", "ströng") == "Basic bcO8bGxlcjpzdHLDtm5n"
    assert encode_basic_auth("åsa", "smörgås") == "Basic w6VzYTpzbcO2cmfDpXM="


def test_rule03_encode_uses_plus_and_slash_of_standard_base64():
    """Rule 3: standard-base64 encodes that"""
    assert encode_basic_auth("me", "ab?cd>") == "Basic bWU6YWI/Y2Q+"
    assert encode_basic_auth("k", "??>>") == "Basic azo/Pz4+"


def test_rule10_scheme_is_matched_without_regard_to_case():
    """Rule 10: The scheme token is matched case-INSENSITIVELY (so 'Basic', 'basic', 'BASIC' all work)"""
    for scheme in ("basic", "BASIC", "bAsIc"):
        assert decode_basic_auth(scheme + " Y2Fyb2w6cGFzcyB3b3Jk") == ("carol", "pass word")


def test_rule11_two_spaces_after_the_scheme_are_rejected():
    """Rule 11: must be followed by exactly one space"""
    with pytest.raises(ValueError):
        decode_basic_auth("Basic  Y2Fyb2w6cGFzcyB3b3Jk")
    with pytest.raises(ValueError):
        decode_basic_auth("Basic   dXNlcjpwd2Q=")


def test_rule12_missing_or_empty_token_raises_value_error():
    """Rule 12: and a non-empty base64 token [...] Raise ValueError if: [...] the token is missing/empty"""
    for header in ("Basic", "Basic ", "basic", "BASIC "):
        with pytest.raises(ValueError):
            decode_basic_auth(header)


def test_rule13_characters_outside_the_alphabet_are_not_skipped():
    """Rule 13: The base64 is decoded (strict"""
    for token in ("dXNl*cjpwdw==", "dXNlcjpw!dw==", "dXNlcjpwdw==."):
        with pytest.raises(ValueError):
            decode_basic_auth("Basic " + token)


def test_rule14_decode_takes_the_standard_alphabet_only():
    """Rule 14: must be valid standard base64"""
    assert decode_basic_auth("Basic bWU6YWI/Y2Q+") == ("me", "ab?cd>")
    with pytest.raises(ValueError):
        decode_basic_auth("Basic bWU6YWI_Y2Q-")


def test_rule15_token_without_its_padding_raises_value_error():
    """Rule 15: with correct padding"""
    for token in ("dXNlcjpwdw", "dXNlcjpwdw=", "dXNlcjpwd2Q"):
        with pytest.raises(ValueError):
            decode_basic_auth("Basic " + token)


def test_rule16_non_ascii_credentials_are_utf8_decoded():
    """Rule 16: then UTF-8 decoded"""
    assert decode_basic_auth("Basic bcO8bGxlcjpzdHLDtm5n") == ("müller", "ströng")
    assert decode_basic_auth("Basic w6VzYTpzbcO2cmfDpXM=") == ("åsa", "smörgås")


def test_rule21_credentials_without_colon_raise_value_error():
    """Rule 21: Raise ValueError if: [...] the decoded string contains no ':'"""
    for token in ("anVzdGFuYW1l", "bm8gY29sb24gaGVyZQ=="):
        with pytest.raises(ValueError):
            decode_basic_auth("Basic " + token)


def test_rule22_worked_example():
    """Rule 22: Example: encode_basic_auth('Aladdin', 'open:sesame') -> 'Basic QWxhZGRpbjpvcGVuOnNlc2FtZQ=='; decode_basic_auth('Basic QWxhZGRpbjpvcGVuOnNlc2FtZQ==') -> ('Aladdin', 'open:sesame')"""
    assert encode_basic_auth("Aladdin", "open:sesame") == "Basic QWxhZGRpbjpvcGVuOnNlc2FtZQ=="
    assert decode_basic_auth("Basic QWxhZGRpbjpvcGVuOnNlc2FtZQ==") == ("Aladdin", "open:sesame")
