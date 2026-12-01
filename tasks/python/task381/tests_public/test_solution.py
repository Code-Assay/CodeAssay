import pytest

from src.solution import CorsPolicy


def test_star_pattern_without_credentials_returns_star():
    policy = CorsPolicy(["*"], ["GET"], ["x-a"], max_age=5)
    assert policy.preflight("https://any.org", "GET", ["X-A"]) == {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET",
        "Access-Control-Allow-Headers": "X-A",
        "Access-Control-Max-Age": "5",
    }
    assert policy.simple_response_headers("http://other") == {"Access-Control-Allow-Origin": "*"}


def test_wildcard_needs_at_least_one_label():
    policy = CorsPolicy(["https://*.example.com"], ["GET"], [])
    assert policy.simple_response_headers("https://a.b.example.com") == {"Access-Control-Allow-Origin": "https://a.b.example.com"}
    assert policy.simple_response_headers("https://.example.com") == {}
    assert policy.simple_response_headers("https://example.com") == {}
    assert policy.simple_response_headers("https://app.example.com.evil") == {}


def test_method_is_case_sensitive_and_headers_are_not():
    policy = CorsPolicy(["https://a.com"], ["GET"], ["X-Token"])
    assert policy.preflight("https://a.com", "get", []) is None
    assert policy.preflight("https://a.com", "GET", ["x-token"])["Access-Control-Allow-Headers"] == "x-token"
    assert policy.preflight("https://a.com", "GET", ["X-TOKEN", "x-Token"])["Access-Control-Allow-Headers"] == "X-TOKEN, x-Token"


def test_max_age_validation():
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [], max_age=-1)
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [], max_age=True)
    with pytest.raises(ValueError):
        CorsPolicy(["*"], ["GET"], [], max_age="600")


def test_port_must_match_exactly():
    policy = CorsPolicy(["https://a.com:8080", "http://*.b.com"], ["GET"], [])
    assert policy.simple_response_headers("https://a.com") == {}
    assert policy.simple_response_headers("https://a.com:8080") != {}
    assert policy.simple_response_headers("https://a.com:80800") == {}
    assert policy.simple_response_headers("http://x.b.com:81") == {}
    assert policy.simple_response_headers("http://x.b.com") != {}


def test_empty_request_headers_and_unknown_header():
    policy = CorsPolicy(["https://a.com"], ["GET"], ["x-a"])
    result = policy.preflight("https://a.com", "GET", [])
    assert result["Access-Control-Allow-Headers"] == ""
    assert "Vary" not in result
    assert policy.preflight("https://a.com", "GET", ["x-a", "x-b"]) is None


def test_credentials_with_wildcard_pattern_and_bad_scheme_patterns():
    policy = CorsPolicy(["https://*.a.com"], ["GET"], [], allow_credentials=True)
    assert policy.simple_response_headers("https://x.a.com") == {
        "Access-Control-Allow-Origin": "https://x.a.com",
        "Access-Control-Allow-Credentials": "true",
        "Vary": "Origin",
    }
    with pytest.raises(ValueError):
        CorsPolicy(["1http://a.com"], ["GET"], [])
    with pytest.raises(ValueError):
        CorsPolicy(["https://a.com:"], ["GET"], [])
