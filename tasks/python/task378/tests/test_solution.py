import pytest

from src.solution import canonical_url, normalize_query


def test_example_from_description():
    assert normalize_query("b=2&a=1&a=%20x") == "a=%20x&a=1&b=2"
    assert canonical_url("HTTP://Example.COM:80/p?z=1&y=2") == "http://example.com/p?y=2&z=1"


def test_plus_becomes_space_and_unreserved_stay_plain():
    assert normalize_query("q=a+b&x=%7E&y=A-b.c_d~") == "q=a%20b&x=~&y=A-b.c_d~"
    assert normalize_query("k%2Bv=1") == "k%2Bv=1"
    assert normalize_query("a=%2f") == "a=%2F"


def test_invalid_percent_escape_raises_value_error():
    with pytest.raises(ValueError):
        normalize_query("a=%zz")
    with pytest.raises(ValueError):
        normalize_query("a=%4")
    with pytest.raises(ValueError):
        normalize_query("a%=1")


def test_empty_query_and_url_without_query():
    assert normalize_query("") == ""
    assert normalize_query("&&") == ""
    assert canonical_url("https://X.com/p?") == "https://x.com/p"
    assert canonical_url("https://X.com/p") == "https://x.com/p"
    assert canonical_url("https://x.com/p?a=1", blacklist=("a",)) == "https://x.com/p"


def test_invalid_utf8_raises_value_error():
    with pytest.raises(ValueError):
        normalize_query("a=%ff")
    with pytest.raises(ValueError):
        normalize_query("%c3=1")


def test_pair_without_equals_and_drop_empty():
    assert normalize_query("flag&a=1") == "a=1&flag="
    assert normalize_query("flag&a=1&b=", drop_empty=True) == "a=1"
    assert normalize_query("flag&a=1&b=", drop_empty=False) == "a=1&b=&flag="


def test_blacklist_and_unsorted_order():
    assert normalize_query("z=1&utm=x&a=2", sort=False, blacklist=("utm",)) == "z=1&a=2"
    assert normalize_query("z=1&utm=x&a=2", blacklist=("utm",)) == "a=2&z=1"
    assert normalize_query("u%74m=x&a=2", blacklist=("utm",)) == "a=2"


def test_url_without_scheme_or_host_raises_value_error():
    with pytest.raises(ValueError):
        canonical_url("example.com/p?a=1")
    with pytest.raises(ValueError):
        canonical_url("http:///p?a=1")
    with pytest.raises(ValueError):
        canonical_url("/p?a=1")


def test_default_ports_are_removed_only_for_matching_scheme():
    assert canonical_url("https://a.com:443/p") == "https://a.com/p"
    assert canonical_url("https://a.com:8443/p") == "https://a.com:8443/p"
    assert canonical_url("https://a.com:80/p") == "https://a.com:80/p"
    assert canonical_url("http://a.com:443/p") == "http://a.com:443/p"
    assert canonical_url("ftp://a.com:21/p") == "ftp://a.com:21/p"


def test_doubled_ampersand_and_empty_key():
    assert normalize_query("a=1&&b=2&") == "a=1&b=2"
    assert normalize_query("=v&a=1") == "=v&a=1"
    assert normalize_query("=") == "="


def test_invalid_port_raises_value_error():
    with pytest.raises(ValueError):
        canonical_url("http://a.com:abc/p")
    with pytest.raises(ValueError):
        canonical_url("http://a.com:70000/p")


def test_unicode_is_encoded_as_uppercase_utf8_escapes():
    assert normalize_query("n=caf%C3%A9") == "n=caf%C3%A9"
    assert normalize_query("n=caf%c3%a9") == "n=caf%C3%A9"
    assert normalize_query("n=café") == "n=caf%C3%A9"


def test_sort_by_key_then_value_and_stable_when_unsorted():
    assert normalize_query("a=2&a=1&a=1&b=0") == "a=1&a=1&a=2&b=0"
    assert normalize_query("b=1&a=2&b=0", sort=False) == "b=1&a=2&b=0"
    assert normalize_query("a=b&a=a%20") == "a=a%20&a=b"
    assert normalize_query("a=10&a=9") == "a=10&a=9"


def test_canonical_url_keeps_path_userinfo_and_fragment():
    url = "HTTPS://User:Pw@Example.com:443/A/B?b=&a=1#Frag"
    assert canonical_url(url) == "https://User:Pw@example.com/A/B?a=1&b=#Frag"
    assert canonical_url(url, drop_empty=True) == "https://User:Pw@example.com/A/B?a=1#Frag"
    assert canonical_url(url, sort=False) == "https://User:Pw@example.com/A/B?b=&a=1#Frag"


def test_ipv6_host_keeps_its_brackets():
    assert canonical_url("HTTP://[::1]:8080/p") == "http://[::1]:8080/p"
    assert canonical_url("http://[2001:DB8::1]:80/p") == "http://[2001:db8::1]/p"


def test_empty_userinfo_is_preserved():
    assert canonical_url("http://@Example.com/p") == "http://@example.com/p"
    assert canonical_url("http://:@Example.com:80/p?b=1&a=2") == "http://:@example.com/p?a=2&b=1"
