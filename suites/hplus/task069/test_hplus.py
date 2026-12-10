import pytest
from src.solution import decode_jwt_header


def test_rule02_segment_with_minus_or_underscore_is_decoded():
    """Rule 2: base64url-encoded"""
    # {"kid":"a>b>c"} holds '-' and {"kid":"abc?d"} holds '_' in the base64url alphabet
    assert decode_jwt_header("eyJraWQiOiJhPmI-YyJ9.payload.sig") == {"kid": "a>b>c"}
    assert decode_jwt_header("eyJraWQiOiJhYmM_ZCJ9.payload.sig") == {"kid": "abc?d"}


def test_rule03_missing_padding_is_added_again():
    """Rule 3: JWT segments omit base64 '=' padding, so the decoder must re-add padding before decoding"""
    # {"alg":"none"} lacks one '=' and {"typ":"JWT"} lacks two
    assert decode_jwt_header("eyJhbGciOiJub25lIn0.payload.sig") == {"alg": "none"}
    assert decode_jwt_header("eyJ0eXAiOiJKV1QifQ.payload.sig") == {"typ": "JWT"}


def test_rule04_token_without_dot_raises_value_error():
    """Rule 4: Raises ValueError if the token has no '.'"""
    # both tokens are valid header segments, {"alg":"HS256"} and {"alg":"ES256","typ":"JWT"}
    for token in ("eyJhbGciOiJIUzI1NiJ9", "eyJhbGciOiJFUzI1NiIsInR5cCI6IkpXVCJ9"):
        with pytest.raises(ValueError):
            decode_jwt_header(token)


def test_rule05_segment_that_is_not_base64url_raises_value_error():
    """Rule 5: the segment is not valid base64url"""
    # a length of 4n + 1 characters is never valid base64, and '$' is outside the alphabet
    for token in ("eyJhb.payload.sig", "eyJhbGciOiJIUzI1NiJ9a.payload.sig", "ab$d.payload.sig"):
        with pytest.raises(ValueError):
            decode_jwt_header(token)


def test_rule08_worked_example():
    """Rule 8: Example: decode_jwt_header("eyJhbGciOiJIUzI1NiJ9.payload.sig") -> {"alg": "HS256"}"""
    assert decode_jwt_header("eyJhbGciOiJIUzI1NiJ9.payload.sig") == {"alg": "HS256"}
