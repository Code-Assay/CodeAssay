# task277 / tests_hidden: 17 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 def _relative(path: str, root: str) -> str:
     root_real = os.path.realpath(root)
     full = os.path.realpath(path)
-    if full != root_real and not full.startswith(root_real.rstrip(os.sep) + os.sep):
+    if full == root_real and not full.startswith(root_real.rstrip(os.sep) + os.sep):
         raise ArchiveError(f"{path!r} is outside {root!r}")
     if not os.path.isfile(full):
         raise ArchiveError(f"{path!r} is not a regular file")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     root_real = os.path.realpath(root)
     full = os.path.realpath(path)
     if full != root_real and not full.startswith(root_real.rstrip(os.sep) + os.sep):
-        raise ArchiveError(f"{path!r} is outside {root!r}")
+        raise ArchiveError(f"XX{path!r} is outside {root!r}XX")
     if not os.path.isfile(full):
         raise ArchiveError(f"{path!r} is not a regular file")
     return os.path.relpath(full, root_real).replace(os.sep, "/")
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     if full != root_real and not full.startswith(root_real.rstrip(os.sep) + os.sep):
         raise ArchiveError(f"{path!r} is outside {root!r}")
     if not os.path.isfile(full):
-        raise ArchiveError(f"{path!r} is not a regular file")
+        raise ArchiveError(f"XX{path!r} is not a regular fileXX")
     return os.path.relpath(full, root_real).replace(os.sep, "/")
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 
 def _entries(data: bytes):
     if data[:4] != MAGIC:
-        raise ArchiveError("bad magic bytes")
+        raise ArchiveError("XXbad magic bytesXX")
     pos = 4
     while pos < len(data):
         if pos + 2 > len(data):
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         raise ArchiveError("bad magic bytes")
     pos = 4
     while pos < len(data):
-        if pos + 2 > len(data):
+        if pos - 2 > len(data):
             raise ArchiveError("truncated archive")
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         raise ArchiveError("bad magic bytes")
     pos = 4
     while pos < len(data):
-        if pos + 2 > len(data):
+        if pos + 3 > len(data):
             raise ArchiveError("truncated archive")
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         raise ArchiveError("bad magic bytes")
     pos = 4
     while pos < len(data):
-        if pos + 2 > len(data):
+        if pos + 2 >= len(data):
             raise ArchiveError("truncated archive")
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     pos = 4
     while pos < len(data):
         if pos + 2 > len(data):
-            raise ArchiveError("truncated archive")
+            raise ArchiveError("XXtruncated archiveXX")
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
         if pos + name_len + 12 > len(data):
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
             raise ArchiveError("truncated archive")
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
-        if pos + name_len + 12 > len(data):
+        if pos - name_len + 12 > len(data):
             raise ArchiveError("truncated archive")
         try:
             name = data[pos:pos + name_len].decode("utf-8")
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
             raise ArchiveError("truncated archive")
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
-        if pos + name_len + 12 > len(data):
+        if pos + name_len - 12 > len(data):
             raise ArchiveError("truncated archive")
         try:
             name = data[pos:pos + name_len].decode("utf-8")
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
         if pos + name_len + 12 > len(data):
-            raise ArchiveError("truncated archive")
+            raise ArchiveError("XXtruncated archiveXX")
         try:
             name = data[pos:pos + name_len].decode("utf-8")
         except UnicodeDecodeError as exc:
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
         try:
             name = data[pos:pos + name_len].decode("utf-8")
         except UnicodeDecodeError as exc:
-            raise ArchiveError("path is not valid UTF-8") from exc
+            raise ArchiveError("XXpath is not valid UTF-8XX") from exc
         pos += name_len
         (size,) = struct.unpack(">Q", data[pos:pos + 8])
         (crc,) = struct.unpack(">I", data[pos + 8:pos + 12])
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         (size,) = struct.unpack(">Q", data[pos:pos + 8])
         (crc,) = struct.unpack(">I", data[pos + 8:pos + 12])
         pos += 12
-        if pos + size > len(data):
+        if pos - size > len(data):
             raise ArchiveError("truncated archive")
         yield name, size, crc, data[pos:pos + size]
         pos += size
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
         (crc,) = struct.unpack(">I", data[pos + 8:pos + 12])
         pos += 12
         if pos + size > len(data):
-            raise ArchiveError("truncated archive")
+            raise ArchiveError("XXtruncated archiveXX")
         yield name, size, crc, data[pos:pos + size]
         pos += size
```

## mutant 77
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
 
 def _safe(name: str) -> None:
     if not name or name.startswith("/") or ".." in name.split("/"):
-        raise ArchiveError(f"unsafe path in archive: {name!r}")
+        raise ArchiveError(f"XXunsafe path in archive: {name!r}XX")
 
 
 def list_archive(archive: str) -> list:
```

## mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -76,7 +76,7 @@
     for name, _, crc, content in _entries(data):
         _safe(name)
         if zlib.crc32(content) != crc:
-            raise ArchiveError(f"CRC mismatch for {name!r}")
+            raise ArchiveError(f"XXCRC mismatch for {name!r}XX")
         target = os.path.join(dest, *name.split("/"))
         os.makedirs(os.path.dirname(target), exist_ok=True)
         with open(target, "wb") as out:
```

## mutant 86
```diff
--- src/solution.py
+++ src/solution.py
@@ -77,7 +77,7 @@
         _safe(name)
         if zlib.crc32(content) != crc:
             raise ArchiveError(f"CRC mismatch for {name!r}")
-        target = os.path.join(dest, *name.split("/"))
+        target = os.path.join(dest, *name.split("XX/XX"))
         os.makedirs(os.path.dirname(target), exist_ok=True)
         with open(target, "wb") as out:
             out.write(content)
```
