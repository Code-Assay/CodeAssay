import pytest

from src.solution import decode_frame, encode_frame


def test_masked_frame_round_trip():
    frame = encode_frame(b"Hello", 1, mask_key=b"\x37\xfa\x21\x3d")
    assert frame == b"\x81\x85\x37\xfa\x21\x3d\x7f\x9f\x4d\x51\x58"
    meta, used = decode_frame(frame)
    assert meta["masked"] is True and meta["payload"] == b"Hello" and used == 11


def test_length_form_boundaries_at_125_and_126():
    f125 = encode_frame(b"a" * 125, 2)
    f126 = encode_frame(b"a" * 126, 2)
    assert f125[1] == 125 and len(f125) == 2 + 125
    assert f126[1] == 126 and f126[2:4] == b"\x00\x7e" and len(f126) == 4 + 126
    assert decode_frame(f126)[1] == 130


def test_truncated_frames_raise_value_error():
    with pytest.raises(ValueError):
        decode_frame(b"\x81")
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x05Hi")
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x82\x37\xfa")


def test_reserved_bits_set_raise_value_error():
    with pytest.raises(ValueError):
        decode_frame(b"\xc1\x02Hi")


def test_overlong_length_form_raises_value_error():
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x7e\x00\x02Hi")
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x7f" + (2).to_bytes(8, "big") + b"Hi")


def test_non_bytes_payload_raises_type_error():
    with pytest.raises(TypeError):
        encode_frame("Hi", 1)
    with pytest.raises(TypeError):
        decode_frame("\x81\x02Hi")


def test_close_frame_rules_and_control_boundary_at_125():
    with pytest.raises(ValueError):
        encode_frame(b"x" * 126, 8)
    assert decode_frame(encode_frame(b"x" * 125, 9))[0]["payload"] == b"x" * 125


def test_continuation_with_fin_false_and_masked_even_length():
    assert encode_frame(b"cd", 0, fin=False) == b"\x00\x02cd"
    frame = encode_frame(b"Hi", 1, mask_key=b"\x01\x02\x03\x04")
    assert frame[1] == 0x82
    assert decode_frame(frame)[0]["payload"] == b"Hi"
    empty = encode_frame(b"", 1, mask_key=b"\x01\x02\x03\x04")
    assert decode_frame(empty)[0]["payload"] == b""


def test_bytearray_payload_raises_type_error():
    with pytest.raises(TypeError):
        encode_frame(bytearray(b"Hi"), 1)
