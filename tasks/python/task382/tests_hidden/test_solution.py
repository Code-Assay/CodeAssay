import pytest

from src.solution import contains, parse_cidr, split, subnet_info, summarize


def test_example_from_description():
    assert subnet_info("192.168.1.0/24")["broadcast"] == "192.168.1.255"
    assert split("10.0.0.0/30", 31) == ["10.0.0.0/31", "10.0.0.2/31"]
    assert summarize(["10.0.0.0/25", "10.0.0.128/25"]) == ["10.0.0.0/24"]


def test_host_bits_and_malformed_octets_raise_value_error():
    for bad in ("10.0.0.1/24", "10.0.0.256/24", "10.0.0.01/24", "10.0.0/24", "10.0.0.0.0/24", "10.0.0.0/33", "10.0.0.0/08", "-1.0.0.0/8"):
        with pytest.raises(ValueError):
            parse_cidr(bad)


def test_missing_slash_and_wrong_type_raise():
    with pytest.raises(ValueError):
        parse_cidr("10.0.0.0")
    with pytest.raises(ValueError):
        parse_cidr("")
    with pytest.raises(TypeError):
        parse_cidr(None)
    with pytest.raises(ValueError):
        parse_cidr("10.0.0.0/")


def test_contains_at_the_block_boundaries():
    assert contains("10.0.0.0/24", "10.0.0.0") is True
    assert contains("10.0.0.0/24", "10.0.0.255") is True
    assert contains("10.0.0.0/24", "10.0.1.0") is False
    assert contains("10.0.0.0/24", "9.255.255.255") is False
    assert contains("10.0.0.8/29", "10.0.0.15") is True
    assert contains("10.0.0.8/29", "10.0.0.16") is False


def test_split_into_four_ascending_blocks():
    assert split("10.0.0.0/24", 26) == ["10.0.0.0/26", "10.0.0.64/26", "10.0.0.128/26", "10.0.0.192/26"]
    assert split("10.0.0.0/23", 24) == ["10.0.0.0/24", "10.0.1.0/24"]
    assert len(split("10.0.0.0/16", 24)) == 256


def test_contains_with_malformed_address_raises_value_error():
    with pytest.raises(ValueError):
        contains("10.0.0.0/24", "10.0.0.1/32")
    with pytest.raises(ValueError):
        contains("10.0.0.0/24", "10.0.0")
    with pytest.raises(ValueError):
        contains("10.0.0.0/24", "10.0.0.256")


def test_summarize_sorts_collapses_duplicates_and_keeps_contained_blocks():
    assert summarize(["10.0.1.0/24", "10.0.0.0/24", "10.0.1.0/24"]) == ["10.0.0.0/23"]
    assert summarize(["192.168.0.0/16", "10.0.0.0/8", "10.0.0.0/8"]) == ["10.0.0.0/8", "192.168.0.0/16"]
    assert summarize(["10.0.0.0/25", "10.0.0.0/24"]) == ["10.0.0.0/24", "10.0.0.0/25"]
    assert summarize([]) == []
    assert summarize(["0.0.0.0/1", "128.0.0.0/1"]) == ["0.0.0.0/0"]


def test_prefix_length_33_is_rejected_everywhere():
    with pytest.raises(ValueError):
        parse_cidr("10.0.0.0/33")
    with pytest.raises(ValueError):
        split("10.0.0.0/24", 33)
    assert split("10.0.0.0/31", 32) == ["10.0.0.0/32", "10.0.0.1/32"]
