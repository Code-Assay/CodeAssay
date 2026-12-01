# task252: WebSocket Frame Codec

## Description

Implement encode_frame(payload: bytes, opcode: int, fin: bool = True, mask_key: bytes | None = None) -> bytes and decode_frame(data: bytes) -> tuple[dict, int] for RFC 6455 framing without extensions. Byte 0 holds the FIN bit (0x80) and the 4-bit opcode; the three RSV bits must be zero. Byte 1 holds the MASK bit (0x80) and a 7-bit length field: a payload of at most 125 bytes puts its length there; 126 to 65535 bytes uses the value 126 followed by a 2-byte big-endian length; longer payloads use 127 followed by an 8-byte big-endian length; the encoder always uses the smallest form that fits. When mask_key is given it must be exactly 4 bytes (ValueError otherwise); the MASK bit is set, the key follows the length, and the payload is XORed byte by byte with key[i % 4]. encode_frame raises ValueError when opcode is outside 0 to 15, when a control frame (opcode 8 or above) has more than 125 bytes of payload or has fin False, and TypeError when payload is not bytes (a bytearray is not accepted). decode_frame parses one frame from the start of data and returns ({'fin': bool, 'opcode': int, 'masked': bool, 'payload': bytes}, bytes_consumed) with the payload unmasked. It raises ValueError when data is shorter than the frame requires, when any RSV bit is set, when a control frame violates the rules above, or when the length uses a longer form than necessary (for example the 126 form for a length below 126, or the 127 form for a length below 65536). Example: encode_frame(b'Hi', 1) == b'\x81\x02Hi' and decode_frame(b'\x81\x02Hi') == ({'fin': True, 'opcode': 1, 'masked': False, 'payload': b'Hi'}, 4).

## Reference solution (src/solution.py)

```python
import struct


def _check_control(opcode: int, fin: bool, length: int) -> None:
    if opcode >= 8 and (length > 125 or not fin):
        raise ValueError("control frames must be final and at most 125 bytes")


def _mask(payload: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % 4] for i, b in enumerate(payload))


def encode_frame(payload: bytes, opcode: int, fin: bool = True, mask_key: bytes | None = None) -> bytes:
    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes")
    if not isinstance(opcode, int) or isinstance(opcode, bool) or not 0 <= opcode <= 15:
        raise ValueError("opcode must be 0 to 15")
    payload = bytes(payload)
    _check_control(opcode, fin, len(payload))
    if mask_key is not None and (not isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 4):
        raise ValueError("mask_key must be exactly 4 bytes")
    head = bytearray([(0x80 if fin else 0) | opcode])
    mask_bit = 0x80 if mask_key is not None else 0
    n = len(payload)
    if n <= 125:
        head.append(mask_bit | n)
    elif n <= 0xFFFF:
        head.append(mask_bit | 126)
        head += struct.pack(">H", n)
    else:
        head.append(mask_bit | 127)
        head += struct.pack(">Q", n)
    if mask_key is not None:
        head += bytes(mask_key)
        payload = _mask(payload, bytes(mask_key))
    return bytes(head) + payload


def decode_frame(data: bytes) -> tuple[dict, int]:
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes")
    data = bytes(data)
    if len(data) < 2:
        raise ValueError("truncated frame header")
    b0, b1 = data[0], data[1]
    if b0 & 0x70:
        raise ValueError("reserved bits must be zero")
    fin = bool(b0 & 0x80)
    opcode = b0 & 0x0F
    masked = bool(b1 & 0x80)
    length = b1 & 0x7F
    pos = 2
    if length == 126:
        if len(data) < 4:
            raise ValueError("truncated extended length")
        length = struct.unpack(">H", data[2:4])[0]
        if length < 126:
            raise ValueError("length uses a longer form than necessary")
        pos = 4
    elif length == 127:
        if len(data) < 10:
            raise ValueError("truncated extended length")
        length = struct.unpack(">Q", data[2:10])[0]
        if length < 0x10000:
            raise ValueError("length uses a longer form than necessary")
        pos = 10
    _check_control(opcode, fin, length)
    key = b""
    if masked:
        key = data[pos:pos + 4]
        if len(key) < 4:
            raise ValueError("truncated mask key")
        pos += 4
    payload = data[pos:pos + length]
    if len(payload) < length:
        raise ValueError("truncated payload")
    if masked:
        payload = _mask(payload, key)
    return {"fin": fin, "opcode": opcode, "masked": masked, "payload": payload}, pos + length
```

## Full test suite (tests/test_solution.py)

```python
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
```
