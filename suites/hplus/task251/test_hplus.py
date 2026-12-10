import pytest

from src.solution import parse_multipart


def test_rule02_boundary_that_is_not_a_str_raises_value_error():
    """Rule 2: boundary must be a str [...] (ValueError otherwise)"""
    with pytest.raises(ValueError):
        parse_multipart(b"--Q--", b"Q")
    with pytest.raises(ValueError):
        parse_multipart(b"--Q--", None)


def test_rule04_body_that_is_not_bytes_raises_type_error():
    """Rule 4: body must be bytes [...] (TypeError otherwise)"""
    with pytest.raises(TypeError):
        parse_multipart(None, "Q")
    with pytest.raises(TypeError):
        parse_multipart(["--Q--"], "Q")
    with pytest.raises(TypeError):
        parse_multipart(12, "Q")


def test_rule05_bytearray_body_raises_type_error():
    """Rule 5: not bytearray (TypeError otherwise)"""
    body = b'--Q\r\nContent-Disposition: form-data; name="k"\r\n\r\nv\r\n--Q--'
    with pytest.raises(TypeError):
        parse_multipart(bytearray(body), "Q")
    with pytest.raises(TypeError):
        parse_multipart(bytearray(b"--Q--\r\n"), "Q")


def test_rule08_delimiter_text_inside_a_line_is_content():
    """Rule 8: A delimiter line starts at the beginning of the body or right after a CRLF"""
    body = b'--Q\r\nContent-Disposition: form-data; name="k"\r\n\r\nab--Q\r\ncd\r\n--Q--'
    assert parse_multipart(body, "Q")[0]["data"] == b"ab--Q\r\ncd"
    body = b'--Q\r\nContent-Disposition: form-data; name="k"\r\n\r\nx --Q-- y\r\n--Q--'
    assert parse_multipart(body, "Q")[0]["data"] == b"x --Q-- y"


def test_rule09_line_that_begins_with_the_delimiter_text_is_content():
    """Rule 9: the delimiter text is followed by CRLF or by the two closing hyphens; a line that merely begins with the delimiter text is content"""
    body = b'--sep\r\nContent-Disposition: form-data; name="k"\r\n\r\none\r\n--separate\r\ntwo\r\n--sep--'
    assert parse_multipart(body, "sep")[0]["data"] == b"one\r\n--separate\r\ntwo"
    body = b'--sep\r\nContent-Disposition: form-data; name="k"\r\n\r\none\r\n--sep-1\r\n--sep--'
    assert parse_multipart(body, "sep")[0]["data"] == b"one\r\n--sep-1"


def test_rule10_text_before_the_first_delimiter_line_is_ignored():
    """Rule 10: Everything before the first delimiter line is a preamble and is ignored"""
    body = (b"This is the preamble.\r\nIt has two lines.\r\n"
            b'--Q\r\nContent-Disposition: form-data; name="k"\r\n\r\nv\r\n--Q--')
    parts = parse_multipart(body, "Q")
    assert len(parts) == 1
    assert parts[0]["name"] == "k"
    assert parts[0]["data"] == b"v"


def test_rule11_text_after_the_closing_delimiter_is_ignored():
    """Rule 11: everything after the closing delimiter is ignored"""
    body = b'--Q\r\nContent-Disposition: form-data; name="k"\r\n\r\nv\r\n--Q--'
    for tail in (b"\r\n", b"\r\nThis is the epilogue.", b"\r\nfirst line\r\nsecond line\r\n"):
        parts = parse_multipart(body + tail, "Q")
        assert len(parts) == 1
        assert parts[0]["name"] == "k"
        assert parts[0]["data"] == b"v"


def test_rule12_every_part_gives_one_dict():
    """Rule 12: Each part begins after a delimiter line and its CRLF"""
    body = (b'--Q\r\nContent-Disposition: form-data; name="first"\r\n\r\nalpha\r\n'
            b'--Q\r\nContent-Disposition: form-data; name="second"\r\n\r\nbeta\r\n'
            b'--Q\r\nContent-Disposition: form-data; name="third"\r\n\r\ngamma\r\n--Q--')
    parts = parse_multipart(body, "Q")
    assert len(parts) == 3
    assert {p["name"]: p["data"] for p in parts} == {"first": b"alpha", "second": b"beta", "third": b"gamma"}


def test_rule29_part_without_content_disposition_raises_value_error():
    """Rule 29: Errors raise ValueError: [...] a part whose Content-Disposition header is missing"""
    with pytest.raises(ValueError):
        parse_multipart(b"--Q\r\nX-Note: 1\r\n\r\nv\r\n--Q--", "Q")
    with pytest.raises(ValueError):
        parse_multipart(b"--Q\r\nContent-Type: text/css\r\nX-Note: 1\r\n\r\nv\r\n--Q--", "Q")


def test_rule30_disposition_other_than_form_data_raises_value_error():
    """Rule 30: Errors raise ValueError: [...] whose first token is not form-data"""
    with pytest.raises(ValueError):
        parse_multipart(b'--Q\r\nContent-Disposition: inline; name="k"\r\n\r\nv\r\n--Q--', "Q")
    with pytest.raises(ValueError):
        parse_multipart(b'--Q\r\nContent-Disposition: file; name="k"; filename="a.txt"\r\n\r\nv\r\n--Q--', "Q")


def test_rule31_disposition_without_name_parameter_raises_value_error():
    """Rule 31: Errors raise ValueError: [...] which has no name parameter"""
    with pytest.raises(ValueError):
        parse_multipart(b"--Q\r\nContent-Disposition: form-data\r\n\r\nv\r\n--Q--", "Q")
    with pytest.raises(ValueError):
        parse_multipart(b'--Q\r\nContent-Disposition: form-data; filename="a.txt"; size=3\r\n\r\nv\r\n--Q--', "Q")


def test_rule32_header_line_without_colon_raises_value_error():
    """Rule 32: Errors raise ValueError: [...] a header line without a colon"""
    with pytest.raises(ValueError):
        parse_multipart(b'--Q\r\nno colon here\r\nContent-Disposition: form-data; name="k"\r\n\r\nv\r\n--Q--', "Q")
    with pytest.raises(ValueError):
        parse_multipart(b'--Q\r\nContent-Disposition: form-data; name="k"\r\nContent-Type\r\n\r\nv\r\n--Q--', "Q")
