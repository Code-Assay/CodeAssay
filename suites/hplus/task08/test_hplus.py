from src.solution import normalize_url


def test_rule04_userinfo_keeps_its_case():
    '''Rule 4: Userinfo ("user:pass@") is preserved verbatim (case kept).'''
    assert normalize_url("https://Alice:SeCreT@Example.org/home") == "https://Alice:SeCreT@example.org/home"
    assert normalize_url("http://ADMIN:Pw9@Shop.Example.NET/x") == "http://ADMIN:Pw9@shop.example.net/x"


def test_rule05_port_80_of_http_is_dropped():
    """Rule 5: Drop the default port for the scheme (80 for http"""
    assert normalize_url("http://example.org:80/docs") == "http://example.org/docs"
    assert normalize_url("http://shop.test:80/") == "http://shop.test/"


def test_rule06_port_443_of_https_is_dropped():
    """Rule 6: 443 for https)"""
    assert normalize_url("https://example.org:443/docs") == "https://example.org/docs"
    assert normalize_url("https://api.test:443/v1/items?x=1") == "https://api.test/v1/items?x=1"


def test_rule07_other_port_is_kept():
    """Rule 7: keep any other port"""
    assert normalize_url("http://example.org:8080/a") == "http://example.org:8080/a"
    assert normalize_url("https://example.org:8443/") == "https://example.org:8443/"
    assert normalize_url("http://example.org:443/a") == "http://example.org:443/a"
    assert normalize_url("https://example.org:80/a") == "https://example.org:80/a"


def test_rule10_runs_of_slashes_are_collapsed():
    """Rule 10: and collapse runs of consecutive slashes into one"""
    assert normalize_url("https://ex.com/a//b///c") == "https://ex.com/a/b/c"
    assert normalize_url("http://ex.com//x") == "http://ex.com/x"


def test_rule12_trailing_slash_is_preserved():
    """Rule 12: A trailing slash is preserved."""
    assert normalize_url("https://ex.com/a/b/") == "https://ex.com/a/b/"
    assert normalize_url("http://ex.com/docs/") == "http://ex.com/docs/"
    assert normalize_url("https://ex.com/a/./b/") == "https://ex.com/a/b/"


def test_rule14_blank_query_values_are_kept():
    '''Rule 14: (blank values are kept, e.g. "a=")'''
    assert normalize_url("https://ex.com/search?q=&page=3") == "https://ex.com/search?page=3&q="
    assert normalize_url("http://ex.com/p?x=") == "http://ex.com/p?x="


def test_rule16_worked_examples():
    '''Rule 16: normalize_url("Example.com") -> "https://example.com/" normalize_url("http://EXAMPLE.com:80///a//b") -> "http://example.com/a/b" normalize_url("https://Ex.com/path?b=2&a=1#frag") -> "https://ex.com/path?a=1&b=2"'''
    assert normalize_url("Example.com") == "https://example.com/"
    assert normalize_url("http://EXAMPLE.com:80///a//b") == "http://example.com/a/b"
    assert normalize_url("https://Ex.com/path?b=2&a=1#frag") == "https://ex.com/path?a=1&b=2"
