import pytest

from src.solution import parse_multipart

ONE = b'--B\r\nContent-Disposition: form-data; name="f"\r\n\r\nhi\r\n--B--'


def test_two_parts_with_file_and_content_type():
    body = (b"--B\r\nContent-Disposition: form-data; name=\"a\"\r\n\r\n1\r\n"
            b"--B\r\nContent-Disposition: form-data; name=\"up\"; filename=\"x.bin\"\r\n"
            b"Content-Type: application/octet-stream\r\n\r\n\x00\x01\r\n--B--\r\n")
    parts = parse_multipart(body, "B")
    assert [p["name"] for p in parts] == ["a", "up"]
    assert parts[1]["filename"] == "x.bin"
    assert parts[1]["content_type"] == "application/octet-stream"
    assert parts[1]["data"] == b"\x00\x01"


def test_preamble_and_epilogue_are_ignored():
    body = b"preamble\r\n" + ONE + b"\r\nepilogue"
    assert parse_multipart(body, "B")[0]["data"] == b"hi"


def test_part_without_disposition_or_name_raises_value_error():
    with pytest.raises(ValueError):
        parse_multipart(b"--B\r\nContent-Type: text/plain\r\n\r\nhi\r\n--B--", "B")
    with pytest.raises(ValueError):
        parse_multipart(b"--B\r\nContent-Disposition: form-data; filename=\"x\"\r\n\r\nhi\r\n--B--", "B")


def test_header_line_without_colon_raises_value_error():
    with pytest.raises(ValueError):
        parse_multipart(b"--B\r\nContent-Disposition: form-data; name=\"f\"\r\nbroken\r\n\r\nhi\r\n--B--", "B")


def test_disposition_not_form_data_raises_value_error():
    with pytest.raises(ValueError):
        parse_multipart(b"--B\r\nContent-Disposition: attachment; name=\"f\"\r\n\r\nhi\r\n--B--", "B")


def test_non_bytes_body_raises_type_error():
    with pytest.raises(TypeError):
        parse_multipart("--B--", "B")


def test_three_parts_keep_order():
    body = b"".join(
        b"--B\r\nContent-Disposition: form-data; name=\"%d\"\r\n\r\n%d\r\n" % (i, i) for i in range(3)
    ) + b"--B--"
    assert [p["name"] for p in parse_multipart(body, "B")] == ["0", "1", "2"]


def test_line_that_only_starts_with_the_delimiter_is_content():
    body = b'--B\r\nContent-Disposition: form-data; name="f"\r\n\r\nhi\r\n--Bx\r\n--B--'
    assert parse_multipart(body, "B")[0]["data"] == b"hi\r\n--Bx"
    body = b"x--B--\r\n" + ONE
    assert parse_multipart(body, "B")[0]["data"] == b"hi"


def test_bytearray_body_raises_type_error():
    with pytest.raises(TypeError):
        parse_multipart(bytearray(b"--B--"), "B")
