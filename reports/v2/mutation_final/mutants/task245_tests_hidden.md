# task245 / tests_hidden: 16 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _read_line(body: bytes, pos: int) -> tuple[bytes, int]:
     end = body.find(CRLF, pos)
-    if end < 0:
+    if end <= 0:
         raise ValueError("line without CRLF")
     return body[pos:end], end + 2
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _read_line(body: bytes, pos: int) -> tuple[bytes, int]:
     end = body.find(CRLF, pos)
-    if end < 0:
+    if end < 1:
         raise ValueError("line without CRLF")
     return body[pos:end], end + 2
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 def _read_line(body: bytes, pos: int) -> tuple[bytes, int]:
     end = body.find(CRLF, pos)
     if end < 0:
-        raise ValueError("line without CRLF")
+        raise ValueError("XXline without CRLFXX")
     return body[pos:end], end + 2
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 def decode_chunked(body: bytes) -> tuple[bytes, dict[str, str]]:
     if not isinstance(body, bytes):
-        raise TypeError("body must be bytes")
+        raise TypeError("XXbody must be bytesXX")
     body = bytes(body)
     if not body:
         raise ValueError("empty body")
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         raise TypeError("body must be bytes")
     body = bytes(body)
     if not body:
-        raise ValueError("empty body")
+        raise ValueError("XXempty bodyXX")
     pos = 0
     out = bytearray()
     while True:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     body = bytes(body)
     if not body:
         raise ValueError("empty body")
-    pos = 0
+    pos = None
     out = bytearray()
     while True:
         line, pos = _read_line(body, pos)
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     out = bytearray()
     while True:
         line, pos = _read_line(body, pos)
-        size_text = line.split(b";", 1)[0].strip()
+        size_text = line.split(b"XX;XX", 1)[0].strip()
         if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
             raise ValueError(f"invalid chunk size: {size_text!r}")
         size = int(size_text, 16)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     out = bytearray()
     while True:
         line, pos = _read_line(body, pos)
-        size_text = line.split(b";", 1)[0].strip()
+        size_text = line.split(b";", 2)[0].strip()
         if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
             raise ValueError(f"invalid chunk size: {size_text!r}")
         size = int(size_text, 16)
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     while True:
         line, pos = _read_line(body, pos)
         size_text = line.split(b";", 1)[0].strip()
-        if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
+        if not size_text or any(c not in b"XX0123456789abcdefABCDEFXX" for c in size_text):
             raise ValueError(f"invalid chunk size: {size_text!r}")
         size = int(size_text, 16)
         if size < 0:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     while True:
         line, pos = _read_line(body, pos)
         size_text = line.split(b";", 1)[0].strip()
-        if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
+        if not size_text and any(c not in b"0123456789abcdefABCDEF" for c in size_text):
             raise ValueError(f"invalid chunk size: {size_text!r}")
         size = int(size_text, 16)
         if size < 0:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         line, pos = _read_line(body, pos)
         size_text = line.split(b";", 1)[0].strip()
         if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
-            raise ValueError(f"invalid chunk size: {size_text!r}")
+            raise ValueError(f"XXinvalid chunk size: {size_text!r}XX")
         size = int(size_text, 16)
         if size < 0:
             raise ValueError("negative chunk size")
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         size_text = line.split(b";", 1)[0].strip()
         if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
             raise ValueError(f"invalid chunk size: {size_text!r}")
-        size = int(size_text, 16)
+        size = int(size_text, 17)
         if size < 0:
             raise ValueError("negative chunk size")
         if size == 0:
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
             raise ValueError(f"invalid chunk size: {size_text!r}")
         size = int(size_text, 16)
         if size < 0:
-            raise ValueError("negative chunk size")
+            raise ValueError("XXnegative chunk sizeXX")
         if size == 0:
             break
         data = body[pos:pos + size]
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
             break
         data = body[pos:pos + size]
         if len(data) < size:
-            raise ValueError("truncated chunk data")
+            raise ValueError("XXtruncated chunk dataXX")
         pos += size
         if body[pos:pos + 2] != CRLF:
             raise ValueError("chunk data not followed by CRLF")
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
             raise ValueError("truncated chunk data")
         pos += size
         if body[pos:pos + 2] != CRLF:
-            raise ValueError("chunk data not followed by CRLF")
+            raise ValueError("XXchunk data not followed by CRLFXX")
         pos += 2
         out.extend(data)
     trailers: dict[str, str] = {}
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
             break
         name, sep, value = line.partition(b":")
         if not sep:
-            raise ValueError("trailer line without colon")
+            raise ValueError("XXtrailer line without colonXX")
         trailers[name.decode("latin-1").strip().lower()] = value.decode("latin-1").strip()
     return bytes(out), trailers
```
