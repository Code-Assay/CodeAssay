import string

from src.solution import gen_token


def test_rule01_token_length_follows_the_stated_formula():
    """Rule 1: returns a URL-safe base64 token encoding n_bytes of [...] bytes [...] has exactly (4*n_bytes + 2)//3 characters (e.g. 22 for 16 bytes, 43 for 32 bytes)"""
    for n_bytes in (9, 11, 12, 20, 33, 64):
        assert len(gen_token(n_bytes)) == (4 * n_bytes + 2) // 3


def test_rule02_calls_return_different_tokens():
    """Rule 2: cryptographically-secure random bytes (use a CSPRNG such as the secrets module)"""
    assert gen_token(12) != gen_token(12)
    tokens = [gen_token(24) for _ in range(10)]
    assert len(set(tokens)) == 10


def test_rule03_tokens_hold_only_characters_of_the_url_safe_alphabet():
    """Rule 3: The URL-safe alphabet is [A-Za-z0-9_-]"""
    allowed = set(string.ascii_letters + string.digits + "_-")
    for n_bytes in (9, 24, 48):
        for _ in range(40):
            assert set(gen_token(n_bytes)) <= allowed


def test_rule07_worked_example():
    '''Rule 7: Example: gen_token(16) -> "dBjftJeZ4CVP-mB92K27uh" (22 chars, varies each call)'''
    first = gen_token(16)
    second = gen_token(16)
    assert len(first) == 22
    assert len(second) == 22
    assert first != second
