# task252 / tests_hidden: 42 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _check_control(opcode: int, fin: bool, length: int) -> None:
     if opcode >= 8 and (length > 125 or not fin):
-        raise ValueError("control frames must be final and at most 125 bytes")
+        raise ValueError("XXcontrol frames must be final and at most 125 bytesXX")
 
 
 def _mask(payload: bytes, key: bytes) -> bytes:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 
 def _mask(payload: bytes, key: bytes) -> bytes:
-    return bytes(b ^ key[i % 4] for i, b in enumerate(payload))
+    return bytes(b & key[i % 4] for i, b in enumerate(payload))
 
 
 def encode_frame(payload: bytes, opcode: int, fin: bool = True, mask_key: bytes | None = None) -> bytes:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 
 def _mask(payload: bytes, key: bytes) -> bytes:
-    return bytes(b ^ key[i % 4] for i, b in enumerate(payload))
+    return bytes(b ^ key[i / 4] for i, b in enumerate(payload))
 
 
 def encode_frame(payload: bytes, opcode: int, fin: bool = True, mask_key: bytes | None = None) -> bytes:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 
 def _mask(payload: bytes, key: bytes) -> bytes:
-    return bytes(b ^ key[i % 4] for i, b in enumerate(payload))
+    return bytes(b ^ key[i % 5] for i, b in enumerate(payload))
 
 
 def encode_frame(payload: bytes, opcode: int, fin: bool = True, mask_key: bytes | None = None) -> bytes:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 def encode_frame(payload: bytes, opcode: int, fin: bool = True, mask_key: bytes | None = None) -> bytes:
     if not isinstance(payload, bytes):
-        raise TypeError("payload must be bytes")
+        raise TypeError("XXpayload must be bytesXX")
     if not isinstance(opcode, int) or isinstance(opcode, bool) or not 0 <= opcode <= 15:
         raise ValueError("opcode must be 0 to 15")
     payload = bytes(payload)
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     if not isinstance(payload, bytes):
         raise TypeError("payload must be bytes")
     if not isinstance(opcode, int) or isinstance(opcode, bool) or not 0 <= opcode <= 15:
-        raise ValueError("opcode must be 0 to 15")
+        raise ValueError("XXopcode must be 0 to 15XX")
     payload = bytes(payload)
     _check_control(opcode, fin, len(payload))
     if mask_key is not None and (not isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 4):
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("opcode must be 0 to 15")
     payload = bytes(payload)
     _check_control(opcode, fin, len(payload))
-    if mask_key is not None and (not isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 4):
+    if mask_key is not None and ( isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 4):
         raise ValueError("mask_key must be exactly 4 bytes")
     head = bytearray([(0x80 if fin else 0) | opcode])
     mask_bit = 0x80 if mask_key is not None else 0
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("opcode must be 0 to 15")
     payload = bytes(payload)
     _check_control(opcode, fin, len(payload))
-    if mask_key is not None and (not isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 4):
+    if mask_key is not None and (not isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 5):
         raise ValueError("mask_key must be exactly 4 bytes")
     head = bytearray([(0x80 if fin else 0) | opcode])
     mask_bit = 0x80 if mask_key is not None else 0
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     payload = bytes(payload)
     _check_control(opcode, fin, len(payload))
     if mask_key is not None and (not isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 4):
-        raise ValueError("mask_key must be exactly 4 bytes")
+        raise ValueError("XXmask_key must be exactly 4 bytesXX")
     head = bytearray([(0x80 if fin else 0) | opcode])
     mask_bit = 0x80 if mask_key is not None else 0
     n = len(payload)
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     _check_control(opcode, fin, len(payload))
     if mask_key is not None and (not isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 4):
         raise ValueError("mask_key must be exactly 4 bytes")
-    head = bytearray([(0x80 if fin else 0) | opcode])
+    head = bytearray([(0x80 if fin else 1) | opcode])
     mask_bit = 0x80 if mask_key is not None else 0
     n = len(payload)
     if n <= 125:
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     if mask_key is not None and (not isinstance(mask_key, (bytes, bytearray)) or len(mask_key) != 4):
         raise ValueError("mask_key must be exactly 4 bytes")
     head = bytearray([(0x80 if fin else 0) | opcode])
-    mask_bit = 0x80 if mask_key is not None else 0
+    mask_bit = 129 if mask_key is not None else 0
     n = len(payload)
     if n <= 125:
         head.append(mask_bit | n)
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     head = bytearray([(0x80 if fin else 0) | opcode])
     mask_bit = 0x80 if mask_key is not None else 0
     n = len(payload)
-    if n <= 125:
+    if n < 125:
         head.append(mask_bit | n)
     elif n <= 0xFFFF:
         head.append(mask_bit | 126)
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     head = bytearray([(0x80 if fin else 0) | opcode])
     mask_bit = 0x80 if mask_key is not None else 0
     n = len(payload)
-    if n <= 125:
+    if n <= 126:
         head.append(mask_bit | n)
     elif n <= 0xFFFF:
         head.append(mask_bit | 126)
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         head.append(mask_bit | 127)
         head += struct.pack(">Q", n)
     if mask_key is not None:
-        head += bytes(mask_key)
+        head = bytes(mask_key)
         payload = _mask(payload, bytes(mask_key))
     return bytes(head) + payload
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         head.append(mask_bit | 127)
         head += struct.pack(">Q", n)
     if mask_key is not None:
-        head += bytes(mask_key)
+        head -= bytes(mask_key)
         payload = _mask(payload, bytes(mask_key))
     return bytes(head) + payload
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
         head += struct.pack(">Q", n)
     if mask_key is not None:
         head += bytes(mask_key)
-        payload = _mask(payload, bytes(mask_key))
+        payload = None
     return bytes(head) + payload
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 
 def decode_frame(data: bytes) -> tuple[dict, int]:
     if not isinstance(data, (bytes, bytearray)):
-        raise TypeError("data must be bytes")
+        raise TypeError("XXdata must be bytesXX")
     data = bytes(data)
     if len(data) < 2:
         raise ValueError("truncated frame header")
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         raise TypeError("data must be bytes")
     data = bytes(data)
     if len(data) < 2:
-        raise ValueError("truncated frame header")
+        raise ValueError("XXtruncated frame headerXX")
     b0, b1 = data[0], data[1]
     if b0 & 0x70:
         raise ValueError("reserved bits must be zero")
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         raise ValueError("truncated frame header")
     b0, b1 = data[0], data[1]
     if b0 & 0x70:
-        raise ValueError("reserved bits must be zero")
+        raise ValueError("XXreserved bits must be zeroXX")
     fin = bool(b0 & 0x80)
     opcode = b0 & 0x0F
     masked = bool(b1 & 0x80)
```

## mutant 88
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     length = b1 & 0x7F
     pos = 2
     if length == 126:
-        if len(data) < 4:
+        if len(data) <= 4:
             raise ValueError("truncated extended length")
         length = struct.unpack(">H", data[2:4])[0]
         if length < 126:
```

## mutant 89
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     length = b1 & 0x7F
     pos = 2
     if length == 126:
-        if len(data) < 4:
+        if len(data) < 5:
             raise ValueError("truncated extended length")
         length = struct.unpack(">H", data[2:4])[0]
         if length < 126:
```

## mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
     pos = 2
     if length == 126:
         if len(data) < 4:
-            raise ValueError("truncated extended length")
+            raise ValueError("XXtruncated extended lengthXX")
         length = struct.unpack(">H", data[2:4])[0]
         if length < 126:
             raise ValueError("length uses a longer form than necessary")
```

## mutant 96
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         if len(data) < 4:
             raise ValueError("truncated extended length")
         length = struct.unpack(">H", data[2:4])[0]
-        if length < 126:
+        if length <= 126:
             raise ValueError("length uses a longer form than necessary")
         pos = 4
     elif length == 127:
```

## mutant 97
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         if len(data) < 4:
             raise ValueError("truncated extended length")
         length = struct.unpack(">H", data[2:4])[0]
-        if length < 126:
+        if length < 127:
             raise ValueError("length uses a longer form than necessary")
         pos = 4
     elif length == 127:
```

## mutant 98
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
             raise ValueError("truncated extended length")
         length = struct.unpack(">H", data[2:4])[0]
         if length < 126:
-            raise ValueError("length uses a longer form than necessary")
+            raise ValueError("XXlength uses a longer form than necessaryXX")
         pos = 4
     elif length == 127:
         if len(data) < 10:
```

## mutant 103
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
             raise ValueError("length uses a longer form than necessary")
         pos = 4
     elif length == 127:
-        if len(data) < 10:
+        if len(data) <= 10:
             raise ValueError("truncated extended length")
         length = struct.unpack(">Q", data[2:10])[0]
         if length < 0x10000:
```

## mutant 104
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
             raise ValueError("length uses a longer form than necessary")
         pos = 4
     elif length == 127:
-        if len(data) < 10:
+        if len(data) < 11:
             raise ValueError("truncated extended length")
         length = struct.unpack(">Q", data[2:10])[0]
         if length < 0x10000:
```

## mutant 105
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         pos = 4
     elif length == 127:
         if len(data) < 10:
-            raise ValueError("truncated extended length")
+            raise ValueError("XXtruncated extended lengthXX")
         length = struct.unpack(">Q", data[2:10])[0]
         if length < 0x10000:
             raise ValueError("length uses a longer form than necessary")
```

## mutant 113
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
             raise ValueError("truncated extended length")
         length = struct.unpack(">Q", data[2:10])[0]
         if length < 0x10000:
-            raise ValueError("length uses a longer form than necessary")
+            raise ValueError("XXlength uses a longer form than necessaryXX")
         pos = 10
     _check_control(opcode, fin, length)
     key = b""
```

## mutant 116
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
             raise ValueError("length uses a longer form than necessary")
         pos = 10
     _check_control(opcode, fin, length)
-    key = b""
+    key = b"XXXX"
     if masked:
         key = data[pos:pos + 4]
         if len(key) < 4:
```

## mutant 117
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
             raise ValueError("length uses a longer form than necessary")
         pos = 10
     _check_control(opcode, fin, length)
-    key = b""
+    key = None
     if masked:
         key = data[pos:pos + 4]
         if len(key) < 4:
```

## mutant 118
```diff
--- src/solution.py
+++ src/solution.py
@@ -67,7 +67,7 @@
     _check_control(opcode, fin, length)
     key = b""
     if masked:
-        key = data[pos:pos + 4]
+        key = data[pos:pos - 4]
         if len(key) < 4:
             raise ValueError("truncated mask key")
         pos += 4
```

## mutant 119
```diff
--- src/solution.py
+++ src/solution.py
@@ -67,7 +67,7 @@
     _check_control(opcode, fin, length)
     key = b""
     if masked:
-        key = data[pos:pos + 4]
+        key = data[pos:pos + 5]
         if len(key) < 4:
             raise ValueError("truncated mask key")
         pos += 4
```

## mutant 120
```diff
--- src/solution.py
+++ src/solution.py
@@ -67,7 +67,7 @@
     _check_control(opcode, fin, length)
     key = b""
     if masked:
-        key = data[pos:pos + 4]
+        key = None
         if len(key) < 4:
             raise ValueError("truncated mask key")
         pos += 4
```

## mutant 121
```diff
--- src/solution.py
+++ src/solution.py
@@ -68,7 +68,7 @@
     key = b""
     if masked:
         key = data[pos:pos + 4]
-        if len(key) < 4:
+        if len(key) <= 4:
             raise ValueError("truncated mask key")
         pos += 4
     payload = data[pos:pos + length]
```

## mutant 122
```diff
--- src/solution.py
+++ src/solution.py
@@ -68,7 +68,7 @@
     key = b""
     if masked:
         key = data[pos:pos + 4]
-        if len(key) < 4:
+        if len(key) < 5:
             raise ValueError("truncated mask key")
         pos += 4
     payload = data[pos:pos + length]
```

## mutant 123
```diff
--- src/solution.py
+++ src/solution.py
@@ -69,7 +69,7 @@
     if masked:
         key = data[pos:pos + 4]
         if len(key) < 4:
-            raise ValueError("truncated mask key")
+            raise ValueError("XXtruncated mask keyXX")
         pos += 4
     payload = data[pos:pos + length]
     if len(payload) < length:
```

## mutant 124
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
         key = data[pos:pos + 4]
         if len(key) < 4:
             raise ValueError("truncated mask key")
-        pos += 4
+        pos = 4
     payload = data[pos:pos + length]
     if len(payload) < length:
         raise ValueError("truncated payload")
```

## mutant 125
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
         key = data[pos:pos + 4]
         if len(key) < 4:
             raise ValueError("truncated mask key")
-        pos += 4
+        pos -= 4
     payload = data[pos:pos + length]
     if len(payload) < length:
         raise ValueError("truncated payload")
```

## mutant 126
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
         key = data[pos:pos + 4]
         if len(key) < 4:
             raise ValueError("truncated mask key")
-        pos += 4
+        pos += 5
     payload = data[pos:pos + length]
     if len(payload) < length:
         raise ValueError("truncated payload")
```
