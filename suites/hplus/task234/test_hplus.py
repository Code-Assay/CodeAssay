import hashlib

import pytest

from src.solution import issue_key, verify_key


def _rng(n):
    return bytes(range(n))


def _record(key):
    prefix, secret = key.split("_", 1)
    return {"prefix": prefix, "lookup": secret[:8], "hash": hashlib.sha256(key.encode("utf-8")).hexdigest()}


def test_rule01_issue_key_returns_a_tuple_of_str_and_dict():
    """Rule 1: -> tuple[str, dict]"""
    result = issue_key("svc", _rng)
    assert isinstance(result, tuple)
    assert isinstance(result[0], str)
    assert isinstance(result[1], dict)


def test_rule04_secret_part_uses_the_url_safe_alphabet():
    """Rule 4: encodes the 24 returned bytes with base64.urlsafe_b64encode"""
    key, _ = issue_key("kv", lambda n: bytes([251, 239, 190]) * 8)
    assert key == "kv_" + "-" * 32
    key, _ = issue_key("kv", lambda n: bytes([255, 224, 62]) * 8)
    assert key == "kv_" + "_-A-" * 8


def test_rule13_prefix_length_outside_2_to_10_raises_value_error():
    """Rule 13: `prefix` must consist of 2 to 10 [...] or issue_key raises ValueError"""
    for bad in ("z", "abcdefghijkl", "keykeykeykeykey"):
        with pytest.raises(ValueError):
            issue_key(bad, _rng)
    for good in ("qz", "qwertyuiop"):
        assert issue_key(good, _rng)[1]["prefix"] == good


def test_rule15_upper_case_letters_raise_value_error():
    """Rule 15: `prefix` must consist of [...] lowercase [...] letters a-z"""
    for bad in ("SVC", "Api", "keyID"):
        with pytest.raises(ValueError):
            issue_key(bad, _rng)


def test_rule16_letters_outside_ascii_raise_value_error():
    """Rule 16: `prefix` must consist of [...] ASCII letters a-z"""
    # "cafe" with e acute, "uber" with u umlaut, and the Greek letters alpha beta gamma
    for bad in ("café", "über", "αβγ"):
        with pytest.raises(ValueError):
            issue_key(bad, _rng)


def test_rule18_prefix_that_is_not_a_str_raises_type_error():
    """Rule 18: a prefix that is not a str raises TypeError"""
    for bad in (42, None, ("s", "v")):
        with pytest.raises(TypeError):
            issue_key(bad, _rng)


def test_rule19_key_is_split_on_its_first_underscore():
    '''Rule 19: splits key on its first "_" into prefix and secret part'''
    key = "svc_" + "A_8A" * 8
    assert verify_key(key, [_record(key)]) is True
    key = "kv_" + "_v7-" * 8
    assert verify_key(key, [_record(key)]) is True


def test_rule20_key_without_underscore_returns_false():
    '''Rule 20: (a key with no "_" returns False)'''
    key = "svc_" + "AQID" * 8
    assert verify_key("svc" + "AQID" * 8, [_record(key)]) is False
    assert verify_key("plainkey", [_record(key)]) is False
    assert verify_key("plainkey", []) is False


def test_rule21_record_with_another_prefix_is_not_selected():
    '''Rule 21: selects the records whose "prefix" equals the prefix'''
    key = "svc_" + "AQID" * 8
    record = _record(key)
    record["prefix"] = "api"
    assert verify_key(key, [record]) is False


def test_rule22_record_with_another_lookup_is_not_selected():
    '''Rule 22: and whose "lookup" equals the first 8 characters of the secret part'''
    key = "svc_" + "AQID" * 8
    record = _record(key)
    record["lookup"] = "ZZZZZZZZ"
    assert verify_key(key, [record]) is False


def test_rule24_every_selected_record_is_compared():
    """Rule 24: of any selected record"""
    first = "svc_AAAAAAAA" + "AQEB" * 6
    second = "svc_AAAAAAAA" + "AgIC" * 6
    records = [_record(first), _record(second)]
    assert verify_key(second, records) is True
    assert verify_key(first, records) is True
