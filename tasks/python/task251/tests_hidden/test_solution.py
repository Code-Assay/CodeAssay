import pytest

from src.solution import parse_multipart

ONE = b'--B\r\nContent-Disposition: form-data; name="f"\r\n\r\nhi\r\n--B--'


def test_worked_example_single_text_part():
    assert parse_multipart(ONE, "B") == [
        {"name": "f", "filename": None, "content_type": "text/plain", "data": b"hi"}
    ]


def test_missing_closing_delimiter_raises_value_error():
    with pytest.raises(ValueError):
        parse_multipart(b'--B\r\nContent-Disposition: form-data; name="f"\r\n\r\nhi\r\n', "B")


def test_empty_content_and_no_parts():
    body = b'--B\r\nContent-Disposition: form-data; name="e"\r\n\r\n\r\n--B--'
    assert parse_multipart(body, "B")[0]["data"] == b""
    assert parse_multipart(b"--B--", "B") == []


def test_header_names_are_case_insensitive_and_bare_values_allowed():
    body = b"--B\r\ncontent-disposition: form-data; name=plain\r\nCONTENT-TYPE: text/html\r\n\r\n<b>\r\n--B--"
    part = parse_multipart(body, "B")[0]
    assert part["name"] == "plain"
    assert part["content_type"] == "text/html"


def test_content_may_contain_crlf_and_dashes():
    body = b"--B\r\nContent-Disposition: form-data; name=\"t\"\r\n\r\nline1\r\n--notB\r\nline3\r\n--B--"
    assert parse_multipart(body, "B")[0]["data"] == b"line1\r\n--notB\r\nline3"


def test_boundary_length_limits():
    with pytest.raises(ValueError):
        parse_multipart(b"----", "")
    with pytest.raises(ValueError):
        parse_multipart(b"--" + b"x" * 71 + b"--", "x" * 71)
    ok = "y" * 70
    assert parse_multipart(("--" + ok + "--").encode(), ok) == []


def test_bare_parameter_and_missing_blank_line():
    body = b'--B\r\nContent-Disposition: form-data; name="f"; bare\r\n--B--'
    part = parse_multipart(body, "B")[0]
    assert part["name"] == "f" and part["data"] == b""


def test_bare_token_before_name_and_empty_quoted_name():
    body = b'--B\r\nContent-Disposition: form-data; bare; name="f"\r\n\r\nx\r\n--B--'
    assert parse_multipart(body, "B")[0]["name"] == "f"
    body = b'--B\r\nContent-Disposition: form-data; name=""\r\n\r\nx\r\n--B--'
    assert parse_multipart(body, "B")[0]["name"] == ""


def test_quoted_parameter_value_may_contain_a_semicolon():
    body = b'--B\r\nContent-Disposition: form-data; name="a;b"; filename="c;d"\r\n\r\nhi\r\n--B--'
    part = parse_multipart(body, "B")[0]
    assert part["name"] == "a;b" and part["filename"] == "c;d"
