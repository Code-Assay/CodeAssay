import pytest

from src.solution import decode_frame, encode_frame


def test_worked_example_short_text_frame():
    assert encode_frame(b"Hi", 1) == b"\x81\x02Hi"
    assert decode_frame(b"\x81\x02Hi") == ({"fin": True, "opcode": 1, "masked": False, "payload": b"Hi"}, 4)


def test_bad_opcode_and_mask_key_raise_value_error():
    with pytest.raises(ValueError):
        encode_frame(b"", 16)
    with pytest.raises(ValueError):
        encode_frame(b"", 1, mask_key=b"abc")


def test_length_form_boundary_at_65536():
    f = encode_frame(b"b" * 65536, 2)
    assert f[1] == 127 and f[2:10] == (65536).to_bytes(8, "big")
    meta, used = decode_frame(f)
    assert len(meta["payload"]) == 65536 and used == 10 + 65536


def test_control_frame_rules():
    close = encode_frame(b"\x03\xe8", 8)
    assert decode_frame(close)[0]["opcode"] == 8
    with pytest.raises(ValueError):
        encode_frame(b"x" * 126, 9)
    with pytest.raises(ValueError):
        encode_frame(b"", 10, fin=False)


def test_fragment_with_fin_false_and_continuation():
    first = encode_frame(b"ab", 1, fin=False)
    last = encode_frame(b"cd", 0, fin=True)
    assert decode_frame(first)[0]["fin"] is False
    assert decode_frame(last)[0] == {"fin": True, "opcode": 0, "masked": False, "payload": b"cd"}


def test_decoder_consumes_only_the_first_frame():
    two = encode_frame(b"a", 1) + encode_frame(b"bc", 1)
    meta, used = decode_frame(two)
    assert meta["payload"] == b"a" and used == 3
    assert decode_frame(two[used:])[0]["payload"] == b"bc"


def test_empty_payload_frames():
    assert encode_frame(b"", 1) == b"\x81\x00"
    assert decode_frame(b"\x81\x00") == ({"fin": True, "opcode": 1, "masked": False, "payload": b""}, 2)


def test_opcode_15_allowed_and_bool_opcode_rejected():
    assert encode_frame(b"", 15) == b"\x8f\x00"
    with pytest.raises(ValueError):
        encode_frame(b"", True)


def test_length_65535_uses_the_16_bit_form():
    frame = encode_frame(b"y" * 65535, 2)
    assert frame[1] == 126
    assert decode_frame(frame)[1] == 4 + 65535


def test_decoder_rejects_control_frame_violations_in_raw_bytes():
    with pytest.raises(ValueError):
        decode_frame(b"\x08\x00")
    with pytest.raises(ValueError):
        decode_frame(b"\x89\x7e\x00\x7e" + b"x" * 126)
    assert decode_frame(b"\x89\x7d" + b"x" * 125)[0]["opcode"] == 9
