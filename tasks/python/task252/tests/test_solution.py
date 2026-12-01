import pytest

from src.solution import decode_frame, encode_frame


def test_worked_example_short_text_frame():
    assert encode_frame(b"Hi", 1) == b"\x81\x02Hi"
    assert decode_frame(b"\x81\x02Hi") == ({"fin": True, "opcode": 1, "masked": False, "payload": b"Hi"}, 4)


def test_masked_frame_round_trip():
    frame = encode_frame(b"Hello", 1, mask_key=b"\x37\xfa\x21\x3d")
    assert frame == b"\x81\x85\x37\xfa\x21\x3d\x7f\x9f\x4d\x51\x58"
    meta, used = decode_frame(frame)
    assert meta["masked"] is True and meta["payload"] == b"Hello" and used == 11


def test_bad_opcode_and_mask_key_raise_value_error():
    with pytest.raises(ValueError):
        encode_frame(b"", 16)
    with pytest.raises(ValueError):
        encode_frame(b"", 1, mask_key=b"abc")


def test_length_form_boundaries_at_125_and_126():
    f125 = encode_frame(b"a" * 125, 2)
    f126 = encode_frame(b"a" * 126, 2)
    assert f125[1] == 125 and len(f125) == 2 + 125
    assert f126[1] == 126 and f126[2:4] == b"\x00\x7e" and len(f126) == 4 + 126
    assert decode_frame(f126)[1] == 130


def test_length_form_boundary_at_65536():
    f = encode_frame(b"b" * 65536, 2)
    assert f[1] == 127 and f[2:10] == (65536).to_bytes(8, "big")
    meta, used = decode_frame(f)
    assert len(meta["payload"]) == 65536 and used == 10 + 65536


def test_truncated_frames_raise_value_error():
    with pytest.raises(ValueError):
        decode_frame(b"\x81")
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x05Hi")
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x82\x37\xfa")


def test_control_frame_rules():
    close = encode_frame(b"\x03\xe8", 8)
    assert decode_frame(close)[0]["opcode"] == 8
    with pytest.raises(ValueError):
        encode_frame(b"x" * 126, 9)
    with pytest.raises(ValueError):
        encode_frame(b"", 10, fin=False)


def test_reserved_bits_set_raise_value_error():
    with pytest.raises(ValueError):
        decode_frame(b"\xc1\x02Hi")


def test_fragment_with_fin_false_and_continuation():
    first = encode_frame(b"ab", 1, fin=False)
    last = encode_frame(b"cd", 0, fin=True)
    assert decode_frame(first)[0]["fin"] is False
    assert decode_frame(last)[0] == {"fin": True, "opcode": 0, "masked": False, "payload": b"cd"}


def test_overlong_length_form_raises_value_error():
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x7e\x00\x02Hi")
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x7f" + (2).to_bytes(8, "big") + b"Hi")


def test_decoder_consumes_only_the_first_frame():
    two = encode_frame(b"a", 1) + encode_frame(b"bc", 1)
    meta, used = decode_frame(two)
    assert meta["payload"] == b"a" and used == 3
    assert decode_frame(two[used:])[0]["payload"] == b"bc"


def test_non_bytes_payload_raises_type_error():
    with pytest.raises(TypeError):
        encode_frame("Hi", 1)
    with pytest.raises(TypeError):
        decode_frame("\x81\x02Hi")


def test_empty_payload_frames():
    assert encode_frame(b"", 1) == b"\x81\x00"
    assert decode_frame(b"\x81\x00") == ({"fin": True, "opcode": 1, "masked": False, "payload": b""}, 2)


def test_close_frame_rules_and_control_boundary_at_125():
    with pytest.raises(ValueError):
        encode_frame(b"x" * 126, 8)
    assert decode_frame(encode_frame(b"x" * 125, 9))[0]["payload"] == b"x" * 125


def test_opcode_15_allowed_and_bool_opcode_rejected():
    assert encode_frame(b"", 15) == b"\x8f\x00"
    with pytest.raises(ValueError):
        encode_frame(b"", True)


def test_continuation_with_fin_false_and_masked_even_length():
    assert encode_frame(b"cd", 0, fin=False) == b"\x00\x02cd"
    frame = encode_frame(b"Hi", 1, mask_key=b"\x01\x02\x03\x04")
    assert frame[1] == 0x82
    assert decode_frame(frame)[0]["payload"] == b"Hi"
    empty = encode_frame(b"", 1, mask_key=b"\x01\x02\x03\x04")
    assert decode_frame(empty)[0]["payload"] == b""


def test_length_65535_uses_the_16_bit_form():
    frame = encode_frame(b"y" * 65535, 2)
    assert frame[1] == 126
    assert decode_frame(frame)[1] == 4 + 65535


def test_bytearray_payload_raises_type_error():
    with pytest.raises(TypeError):
        encode_frame(bytearray(b"Hi"), 1)


def test_decoder_rejects_control_frame_violations_in_raw_bytes():
    with pytest.raises(ValueError):
        decode_frame(b"\x08\x00")
    with pytest.raises(ValueError):
        decode_frame(b"\x89\x7e\x00\x7e" + b"x" * 126)
    assert decode_frame(b"\x89\x7d" + b"x" * 125)[0]["opcode"] == 9
