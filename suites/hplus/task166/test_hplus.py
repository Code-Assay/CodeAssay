from src.solution import parse_query_string


def test_rule06_empty_segments_are_skipped():
    """Rule 6: Empty segments produced by leading/trailing/doubled '&' (e.g. '&&' or a trailing '&') are skipped entirely"""
    assert parse_query_string("&k=v") == {"k": ["v"]}
    assert parse_query_string("k=v&") == {"k": ["v"]}
    assert parse_query_string("p=1&&q=2") == {"p": ["1"], "q": ["2"]}


def test_rule08_plus_is_decoded_to_a_space():
    """Rule 8: and '+' is decoded to a space"""
    assert parse_query_string("city=New+York") == {"city": ["New York"]}
    assert parse_query_string("first+name=Ada") == {"first name": ["Ada"]}


def test_rule11_keys_keep_their_case():
    """Rule 11: Keys are kept case-sensitive (verbatim after decoding)"""
    assert parse_query_string("Name=x") == {"Name": ["x"]}
    assert parse_query_string("id=1&ID=2&Id=3") == {"id": ["1"], "ID": ["2"], "Id": ["3"]}


def test_rule13_malformed_percent_escapes_are_left_as_is():
    """Rule 13: Malformed percent escapes are left as-is by unquote_plus and never raise"""
    assert parse_query_string("a=%zz") == {"a": ["%zz"]}
    assert parse_query_string("rate=100%") == {"rate": ["100%"]}
    assert parse_query_string("%g1=v") == {"%g1": ["v"]}
