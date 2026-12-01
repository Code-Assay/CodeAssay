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
