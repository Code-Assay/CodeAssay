import pytest

from src.solution import decode_frame, encode_frame


def test_rule05_two_byte_length_is_big_endian():
    """Rule 5: big-endian"""
    f300 = encode_frame(b"q" * 300, 2)
    assert f300[1] == 126 and f300[2:4] == b"\x01\x2c"
    f1000 = encode_frame(b"q" * 1000, 1)
    assert f1000[1] == 126 and f1000[2:4] == b"\x03\xe8"


def test_rule08_mask_bit_is_set_when_a_key_is_given():
    """Rule 8: the MASK bit is set"""
    short = encode_frame(b"abc", 2, mask_key=b"\x10\x20\x30\x40")
    assert short[1] & 0x80 == 0x80
    longer = encode_frame(b"z" * 200, 2, mask_key=b"\x10\x20\x30\x40")
    assert longer[1] & 0x80 == 0x80


def test_rule09_key_follows_the_length():
    """Rule 9: the key follows the length"""
    key = b"\x10\x20\x30\x40"
    short = encode_frame(b"abc", 2, mask_key=key)
    assert short[2:6] == key and len(short) == 2 + 4 + 3
    longer = encode_frame(b"z" * 200, 2, mask_key=key)
    assert longer[4:8] == key and len(longer) == 4 + 4 + 200


def test_rule10_payload_is_xored_with_the_key():
    """Rule 10: and the payload is XORed byte by byte with key[i % 4]"""
    key = b"\xa1\xb2\xc3\xd4"
    payload = b"frames"
    frame = encode_frame(payload, 2, mask_key=key)
    assert frame[6:] == bytes(b ^ key[i % 4] for i, b in enumerate(payload))
    assert frame[6:] == b"\xc7\xc0\xa2\xb9\xc4\xc1"


def test_rule14_payload_that_is_not_bytes_raises_type_error():
    """Rule 14: and TypeError when payload is not bytes"""
    with pytest.raises(TypeError):
        encode_frame("payload", 2)
    with pytest.raises(TypeError):
        encode_frame([104, 105], 2)
    with pytest.raises(TypeError):
        encode_frame(12, 2)


def test_rule15_bytearray_payload_is_not_accepted():
    """Rule 15: (a bytearray is not accepted)"""
    with pytest.raises(TypeError):
        encode_frame(bytearray(b"ping"), 9)
    with pytest.raises(TypeError):
        encode_frame(bytearray(), 2)


def test_rule18_decoder_returns_the_unmasked_payload():
    """Rule 18: with the payload unmasked"""
    key = b"\x0f\xf0\x55\xaa"
    plain = b"socket"
    masked = bytes(b ^ key[i % 4] for i, b in enumerate(plain))
    meta, _ = decode_frame(b"\x82\x86" + key + masked)
    assert meta["payload"] == plain


def test_rule19_data_shorter_than_the_frame_raises_value_error():
    """Rule 19: It raises ValueError when data is shorter than the frame requires"""
    with pytest.raises(ValueError):
        decode_frame(b"\x82\x0aabc")
    with pytest.raises(ValueError):
        decode_frame(b"\x82\x7e\x01\x00" + b"z" * 255)
    with pytest.raises(ValueError):
        decode_frame(b"\x81\x83\x01\x02\x03\x04ab")


def test_rule20_each_rsv_bit_raises_value_error():
    """Rule 20: when any RSV bit is set"""
    with pytest.raises(ValueError):
        decode_frame(b"\xa1\x02ok")
    with pytest.raises(ValueError):
        decode_frame(b"\x91\x02ok")
    with pytest.raises(ValueError):
        decode_frame(b"\xf2\x00")


def test_rule22_longer_length_form_than_necessary_raises_value_error():
    """Rule 22: or when the length uses a longer form than necessary (for example the 126 form for a length below 126, or the 127 form for a length below 65536)"""
    with pytest.raises(ValueError):
        decode_frame(b"\x82\x7e\x00\x7d" + b"k" * 125)
    with pytest.raises(ValueError):
        decode_frame(b"\x82\x7f" + (300).to_bytes(8, "big") + b"k" * 300)
    with pytest.raises(ValueError):
        decode_frame(b"\x82\x7f" + (65535).to_bytes(8, "big") + b"k" * 65535)
