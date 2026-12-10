import pytest

from src.solution import canonical_url, normalize_query


def test_rule02_leading_ampersand_gives_no_pair():
    """Rule 2: pieces that are empty (from a leading [...] '&') are skipped"""
    assert normalize_query("&a=1") == "a=1"
    assert normalize_query("&x=1&y=2") == "x=1&y=2"


def test_rule03_trailing_ampersand_gives_no_pair():
    """Rule 3: pieces that are empty (from a [...] trailing [...] '&') are skipped"""
    assert normalize_query("a=1&") == "a=1"
    assert normalize_query("x=1&y=2&") == "x=1&y=2"


def test_rule04_doubled_ampersand_gives_no_pair():
    """Rule 4: pieces that are empty (from a [...] doubled '&') are skipped"""
    assert normalize_query("k=v&&m=n") == "k=v&m=n"
    assert normalize_query("p=0&&q=1&&r=2") == "p=0&q=1&r=2"


def test_rule05_pair_is_split_at_the_first_equals_sign():
    """Rule 5: each pair is split at its first '='"""
    assert normalize_query("a=b=c") == "a=b%3Dc"
    assert normalize_query("expr=x==y") == "expr=x%3D%3Dy"


def test_rule06_pair_without_equals_sign_has_empty_value():
    """Rule 6: a pair without '=' has an empty value"""
    assert normalize_query("debug") == "debug="
    assert normalize_query("x=1&verbose") == "verbose=&x=1"


def test_rule07_plus_becomes_a_space_in_key_and_value():
    """Rule 7: in every key and value '+' becomes a space"""
    assert normalize_query("first+name=Ada+L") == "first%20name=Ada%20L"
    assert normalize_query("q=+") == "q=%20"


def test_rule09_escapes_are_decoded_as_utf8():
    """Rule 9: decoded as UTF-8"""
    assert normalize_query("caf%C3%A9=1&a=2", blacklist=("café",)) == "a=2"
    assert normalize_query("%E2%82%AC=5&b=1", blacklist=("€",)) == "b=1"


def test_rule14_drop_empty_removes_pairs_with_empty_value():
    """Rule 14: pairs whose decoded value is empty are removed when drop_empty is True"""
    assert normalize_query("a=&b=2&c=", drop_empty=True) == "b=2"
    assert normalize_query("x=1&y=", drop_empty=True) == "x=1"


def test_rule17_sort_compares_the_decoded_texts():
    """Rule 17: sorted by decoded key then decoded value"""
    assert normalize_query("a=%7A&a=b") == "a=b&a=z"
    assert normalize_query("v=%7B&v=a") == "v=a&v=%7B"
    assert normalize_query("%7A=1&b=2") == "b=2&z=1"


def test_rule19_unreserved_punctuation_stays_unchanged():
    """Rule 19: leaves only the unreserved characters (letters, digits, '-', '.', '_', '~') unchanged"""
    assert normalize_query("file-name=v1.2_final~") == "file-name=v1.2_final~"
    assert normalize_query("k=%2D%2E%5F%7E") == "k=-._~"


def test_rule20_characters_outside_the_unreserved_set_are_encoded():
    """Rule 20: encodes every other character"""
    assert normalize_query("u=a/b") == "u=a%2Fb"
    assert normalize_query("path=%2Fhome%2Fx") == "path=%2Fhome%2Fx"
    assert normalize_query("t=a:b@c!d") == "t=a%3Ab%40c%21d"


def test_rule21_non_ascii_character_is_encoded_as_utf8_bytes():
    """Rule 21: as its UTF-8 bytes"""
    assert normalize_query("name=Zoë") == "name=Zo%C3%AB"
    assert normalize_query("price=€5") == "price=%E2%82%AC5"


def test_rule22_escapes_are_written_in_uppercase():
    """Rule 22: in uppercase %XX form"""
    assert normalize_query("x=%3a%3b") == "x=%3A%3B"
    assert normalize_query("t=a,b") == "t=a%2Cb"


def test_rule24_pair_with_empty_key_is_kept():
    """Rule 24: An empty key is kept"""
    assert normalize_query("=only") == "=only"
    assert normalize_query("k=1&=0") == "=0&k=1"


def test_rule31_keyword_arguments_reach_normalize_query():
    """Rule 31: with the same keyword arguments"""
    assert canonical_url("http://h.org/p?b=2&a=1", sort=False) == "http://h.org/p?b=2&a=1"
    assert canonical_url("http://h.org/p?a=&b=1", drop_empty=True) == "http://h.org/p?b=1"
    assert canonical_url("http://h.org/p?token=x&q=1", blacklist=("token",)) == "http://h.org/p?q=1"


def test_rule32_path_is_unchanged():
    """Rule 32: rebuilds the URL with the path [...] unchanged"""
    assert canonical_url("http://h.org/Docs/ReadMe.TXT") == "http://h.org/Docs/ReadMe.TXT"
    assert canonical_url("http://h.org/a%2fb/%7Euser?x=1") == "http://h.org/a%2fb/%7Euser?x=1"


def test_rule33_user_information_is_unchanged():
    """Rule 33: rebuilds the URL with the [...] user information [...] unchanged"""
    assert canonical_url("https://Admin:S3cret@host.org/x") == "https://Admin:S3cret@host.org/x"
    assert canonical_url("ftp://Anon@files.example.net/pub") == "ftp://Anon@files.example.net/pub"


def test_rule34_empty_user_information_is_kept():
    """Rule 34: (an empty user information part before '@' included)"""
    assert canonical_url("https://@example.org/a?x=1") == "https://@example.org/a?x=1"
    assert canonical_url("http://@example.org:8080/") == "http://@example.org:8080/"


def test_rule35_fragment_is_unchanged():
    """Rule 35: rebuilds the URL with the [...] fragment unchanged"""
    assert canonical_url("http://h.org/p#Section-2") == "http://h.org/p#Section-2"
    assert canonical_url("http://h.org/p?b=1&a=2#Top") == "http://h.org/p?a=2&b=1#Top"


def test_rule37_url_with_host_and_no_scheme_raises_value_error():
    """Rule 37: A url without a scheme [...] raises ValueError"""
    with pytest.raises(ValueError):
        canonical_url("//example.com/p?a=1")
    with pytest.raises(ValueError):
        canonical_url("//user@example.org:8080/x")


def test_rule38_url_with_scheme_and_no_host_raises_value_error():
    """Rule 38: or without a host raises ValueError"""
    with pytest.raises(ValueError):
        canonical_url("https:///only/path")
    with pytest.raises(ValueError):
        canonical_url("file:///tmp/x")
