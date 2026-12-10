import pytest

from src.solution import CorsPolicy


def test_rule03_scheme_must_start_with_a_letter():
    """Rule 3: starting with a letter"""
    for bad in ("9p://a.com", "+tcp://a.com", "-x://a.com", ".net://a.com", "2://*.a.com"):
        with pytest.raises(ValueError):
            CorsPolicy([bad], ["GET"], [])


def test_rule05_port_must_be_digits():
    """Rule 5: and the port is digits"""
    for bad in ("https://a.com:http", "https://a.com:80a", "https://*.a.com:x"):
        with pytest.raises(ValueError):
            CorsPolicy([bad], ["GET"], [])


def test_rule10_max_age_that_is_not_an_int_raises_value_error():
    """Rule 10: max_age must be an int"""
    for bad in (2.5, "60", None):
        with pytest.raises(ValueError):
            CorsPolicy(["https://a.com"], ["GET"], [], max_age=bad)


def test_rule11_bool_max_age_raises_value_error():
    """Rule 11: that is not a bool"""
    with pytest.raises(ValueError):
        CorsPolicy(["https://a.com"], ["GET"], [], max_age=False)
    with pytest.raises(ValueError):
        CorsPolicy(["https://a.com"], ["GET"], ["x-a"], False, True)


def test_rule12_negative_max_age_raises_value_error():
    """Rule 12: and is not negative"""
    for bad in (-5, -600):
        with pytest.raises(ValueError):
            CorsPolicy(["https://a.com"], ["GET"], [], max_age=bad)


def test_rule16_wildcard_does_not_match_an_empty_label():
    """Rule 16: non-empty text"""
    policy = CorsPolicy(["https://*.shop.test", "http://*.intra.net:8080"], ["GET"], [])
    assert policy.simple_response_headers("https://.shop.test") == {}
    assert policy.preflight("https://.shop.test", "GET", []) is None
    assert policy.simple_response_headers("http://.intra.net:8080") == {}


def test_rule17_wildcard_matches_several_labels():
    """Rule 17: that may contain dots"""
    policy = CorsPolicy(["https://*.shop.test"], ["GET"], [])
    assert policy.simple_response_headers("https://eu.west.shop.test") == {
        "Access-Control-Allow-Origin": "https://eu.west.shop.test"
    }
    assert policy.preflight("https://a.b.c.shop.test", "GET", []) is not None


def test_rule20_method_that_is_not_allowed_returns_none():
    """Rule 20: when method is not in allowed_methods"""
    policy = CorsPolicy(["https://a.com"], ["GET", "POST"], ["x-a"])
    assert policy.preflight("https://a.com", "DELETE", []) is None
    assert policy.preflight("https://a.com", "PATCH", ["x-a"]) is None


def test_rule21_method_comparison_is_case_sensitive():
    """Rule 21: compared case-sensitively"""
    policy = CorsPolicy(["https://a.com"], ["POST", "Put"], [])
    assert policy.preflight("https://a.com", "post", []) is None
    assert policy.preflight("https://a.com", "Post", []) is None
    assert policy.preflight("https://a.com", "PUT", []) is None
    assert policy.preflight("https://a.com", "Put", []) is not None


def test_rule22_request_header_that_is_not_allowed_returns_none():
    """Rule 22: or when any of request_headers is not in allowed_headers"""
    policy = CorsPolicy(["https://a.com"], ["GET"], ["content-type", "x-trace"])
    assert policy.preflight("https://a.com", "GET", ["authorization"]) is None
    assert policy.preflight("https://a.com", "GET", ["content-type", "x-trace", "x-other"]) is None
    assert policy.preflight("https://a.com", "GET", ["x-other", "content-type"]) is None


def test_rule30_request_headers_are_joined_by_comma_and_space():
    """Rule 30: request_headers joined by ', ' [...] (an empty string for no headers)"""
    policy = CorsPolicy(["https://a.com"], ["GET"], ["x-a", "x-b", "x-c"])
    assert policy.preflight("https://a.com", "GET", ["x-a", "x-b"])["Access-Control-Allow-Headers"] == "x-a, x-b"
    assert policy.preflight("https://a.com", "GET", ["x-a", "x-b", "x-c"])["Access-Control-Allow-Headers"] == "x-a, x-b, x-c"
    assert policy.preflight("https://a.com", "GET", [])["Access-Control-Allow-Headers"] == ""


def test_rule31_request_headers_keep_the_request_order():
    """Rule 31: in request order"""
    policy = CorsPolicy(["https://a.com"], ["GET"], ["x-a", "x-b", "x-c"])
    assert policy.preflight("https://a.com", "GET", ["x-c", "x-a", "x-b"])["Access-Control-Allow-Headers"] == "x-c, x-a, x-b"
    assert policy.preflight("https://a.com", "GET", ["x-b", "x-a"])["Access-Control-Allow-Headers"] == "x-b, x-a"


def test_rule37_simple_response_headers_with_credentials():
    """Rule 37: and, when credentials are on, the same 'Access-Control-Allow-Credentials' and 'Vary' entries"""
    policy = CorsPolicy(["https://shop.test:8443"], ["GET"], [], allow_credentials=True)
    result = policy.simple_response_headers("https://shop.test:8443")
    assert result["Access-Control-Allow-Credentials"] == "true"
    assert result["Vary"] == "Origin"
