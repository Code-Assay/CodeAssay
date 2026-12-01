import pytest

from src.solution import canonical_url, normalize_query


def test_plus_becomes_space_and_unreserved_stay_plain():
    assert normalize_query("q=a+b&x=%7E&y=A-b.c_d~") == "q=a%20b&x=~&y=A-b.c_d~"
    assert normalize_query("k%2Bv=1") == "k%2Bv=1"
    assert normalize_query("a=%2f") == "a=%2F"


def test_empty_query_and_url_without_query():
    assert normalize_query("") == ""
    assert normalize_query("&&") == ""
    assert canonical_url("https://X.com/p?") == "https://x.com/p"
    assert canonical_url("https://X.com/p") == "https://x.com/p"
    assert canonical_url("https://x.com/p?a=1", blacklist=("a",)) == "https://x.com/p"


def test_pair_without_equals_and_drop_empty():
    assert normalize_query("flag&a=1") == "a=1&flag="
    assert normalize_query("flag&a=1&b=", drop_empty=True) == "a=1"
    assert normalize_query("flag&a=1&b=", drop_empty=False) == "a=1&b=&flag="


def test_url_without_scheme_or_host_raises_value_error():
    with pytest.raises(ValueError):
        canonical_url("example.com/p?a=1")
    with pytest.raises(ValueError):
        canonical_url("http:///p?a=1")
    with pytest.raises(ValueError):
        canonical_url("/p?a=1")


def test_doubled_ampersand_and_empty_key():
    assert normalize_query("a=1&&b=2&") == "a=1&b=2"
    assert normalize_query("=v&a=1") == "=v&a=1"
    assert normalize_query("=") == "="


def test_unicode_is_encoded_as_uppercase_utf8_escapes():
    assert normalize_query("n=caf%C3%A9") == "n=caf%C3%A9"
    assert normalize_query("n=caf%c3%a9") == "n=caf%C3%A9"
    assert normalize_query("n=café") == "n=caf%C3%A9"


def test_canonical_url_keeps_path_userinfo_and_fragment():
    url = "HTTPS://User:Pw@Example.com:443/A/B?b=&a=1#Frag"
    assert canonical_url(url) == "https://User:Pw@example.com/A/B?a=1&b=#Frag"
    assert canonical_url(url, drop_empty=True) == "https://User:Pw@example.com/A/B?a=1#Frag"
    assert canonical_url(url, sort=False) == "https://User:Pw@example.com/A/B?b=&a=1#Frag"


def test_empty_userinfo_is_preserved():
    assert canonical_url("http://@Example.com/p") == "http://@example.com/p"
    assert canonical_url("http://:@Example.com:80/p?b=1&a=2") == "http://:@example.com/p?a=2&b=1"
