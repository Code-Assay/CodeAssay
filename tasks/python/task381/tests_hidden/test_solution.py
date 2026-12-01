import pytest

from src.solution import CorsPolicy


def test_example_from_description():
    policy = CorsPolicy(["https://*.example.com"], ["GET", "POST"], ["content-type"])
    assert policy.preflight("https://app.example.com", "POST", ["Content-Type"]) == {
        "Access-Control-Allow-Origin": "https://app.example.com",
        "Access-Control-Allow-Methods": "GET, POST",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Max-Age": "600",
    }
    assert policy.preflight("https://example.com", "POST", ["Content-Type"]) is None
    assert policy.preflight("http://app.example.com", "POST", ["Content-Type"]) is None


def test_star_with_credentials_raises_value_error():
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [], allow_credentials=True)
    with pytest.raises(ValueError):
        CorsPolicy(["https://a.com", "*"], ["GET"], [], allow_credentials=True)


def test_invalid_origin_patterns_raise_value_error():
    for bad in ("Example.com", "https://Example.com", "example.com", "https://*example.com", "", "https://a.com/", "https://a.com/path"):
        with pytest.raises(ValueError):
            CorsPolicy([bad], ["GET"], [])


def test_credentials_add_headers_and_echo_origin():
    policy = CorsPolicy(["https://a.com"], ["PUT", "GET"], ["a"], allow_credentials=True, max_age=0)
    assert policy.preflight("https://a.com", "PUT", ["A"]) == {
        "Access-Control-Allow-Origin": "https://a.com",
        "Access-Control-Allow-Methods": "PUT, GET",
        "Access-Control-Allow-Headers": "A",
        "Access-Control-Max-Age": "0",
        "Access-Control-Allow-Credentials": "true",
        "Vary": "Origin",
    }


def test_simple_response_headers_match_and_mismatch():
    policy = CorsPolicy(["https://a.com", "https://b.com:8443"], ["GET"], [])
    assert policy.simple_response_headers("https://a.com") == {"Access-Control-Allow-Origin": "https://a.com"}
    assert policy.simple_response_headers("https://b.com:8443") == {"Access-Control-Allow-Origin": "https://b.com:8443"}
    assert policy.simple_response_headers("https://c.com") == {}
    assert policy.simple_response_headers("https://A.com") == {}


def test_methods_and_headers_must_be_non_empty_strings():
    with pytest.raises(ValueError):
        CorsPolicy(["*"], [""], ["a"])
    with pytest.raises(ValueError):
        CorsPolicy(["*"], "GET", ["a"])
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [""])
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET", 5], [])
    with pytest.raises(ValueError):
        CorsPolicy(["HTTPS://a.com"], ["GET"], [])


def test_first_matching_pattern_decides():
    policy = CorsPolicy(["https://a.com", "*"], ["GET"], [], max_age=0)
    assert policy.simple_response_headers("https://a.com") == {"Access-Control-Allow-Origin": "https://a.com"}
    assert policy.simple_response_headers("https://b.com") == {"Access-Control-Allow-Origin": "*"}
    reversed_policy = CorsPolicy(["*", "https://a.com"], ["GET"], [])
    assert reversed_policy.simple_response_headers("https://a.com") == {"Access-Control-Allow-Origin": "*"}


def test_pattern_with_trailing_newline_is_invalid():
    with pytest.raises(ValueError):
        CorsPolicy(["https://a.com\n"], ["GET"], [])
    with pytest.raises(ValueError):
        CorsPolicy(["https://*.a.com\n"], ["GET"], [])
