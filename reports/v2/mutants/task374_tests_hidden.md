# task374 / tests_hidden: 21 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def parse_headers(raw: bytes) -> list[tuple[str, str]]:
     text = raw.decode("latin-1")
-    if text.startswith("\r\n"):
+    if text.startswith("XX\r\nXX"):
         return []
     end = text.find("\r\n\r\n")
     if end < 0:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     if text.startswith("\r\n"):
         return []
     end = text.find("\r\n\r\n")
-    if end < 0:
+    if end <= 0:
         raise ValueError("header block is not terminated by an empty line")
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     if text.startswith("\r\n"):
         return []
     end = text.find("\r\n\r\n")
-    if end < 0:
+    if end < 1:
         raise ValueError("header block is not terminated by an empty line")
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         return []
     end = text.find("\r\n\r\n")
     if end < 0:
-        raise ValueError("header block is not terminated by an empty line")
+        raise ValueError("XXheader block is not terminated by an empty lineXX")
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
         if "\r" in line or "\n" in line:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         raise ValueError("header block is not terminated by an empty line")
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
-        if "\r" in line or "\n" in line:
+        if "XX\rXX" in line or "\n" in line:
             raise ValueError("bare CR or LF inside a header line")
         if line[:1] in (" ", "\t"):
             if not headers:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         raise ValueError("header block is not terminated by an empty line")
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
-        if "\r" in line or "\n" in line:
+        if "\r" in line or "XX\nXX" in line:
             raise ValueError("bare CR or LF inside a header line")
         if line[:1] in (" ", "\t"):
             if not headers:
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         raise ValueError("header block is not terminated by an empty line")
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
-        if "\r" in line or "\n" in line:
+        if "\r" in line and "\n" in line:
             raise ValueError("bare CR or LF inside a header line")
         if line[:1] in (" ", "\t"):
             if not headers:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
         if "\r" in line or "\n" in line:
-            raise ValueError("bare CR or LF inside a header line")
+            raise ValueError("XXbare CR or LF inside a header lineXX")
         if line[:1] in (" ", "\t"):
             if not headers:
                 raise ValueError("line fold before any header field")
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
             raise ValueError("bare CR or LF inside a header line")
         if line[:1] in (" ", "\t"):
             if not headers:
-                raise ValueError("line fold before any header field")
+                raise ValueError("XXline fold before any header fieldXX")
             name, value = headers[-1]
             headers[-1] = (name, value + " " + line.strip())
             continue
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             headers[-1] = (name, value + " " + line.strip())
             continue
         if ":" not in line:
-            raise ValueError(f"header line without a colon: {line!r}")
+            raise ValueError(f"XXheader line without a colon: {line!r}XX")
         name, value = line.split(":", 1)
         name = name.strip()
         if not _TOKEN.match(name):
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             continue
         if ":" not in line:
             raise ValueError(f"header line without a colon: {line!r}")
-        name, value = line.split(":", 1)
+        name, value = line.split(":", 2)
         name = name.strip()
         if not _TOKEN.match(name):
             raise ValueError(f"invalid header name: {name!r}")
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, value = line.split(":", 1)
         name = name.strip()
         if not _TOKEN.match(name):
-            raise ValueError(f"invalid header name: {name!r}")
+            raise ValueError(f"XXinvalid header name: {name!r}XX")
         headers.append((name.lower(), value.strip()))
     return headers
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 
 
 def get_header(headers: list[tuple[str, str]], name: str) -> str | None:
-    wanted = name.lower()
+    wanted = None
     for key, value in headers:
         if key.lower() == wanted:
             return value
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 def get_header(headers: list[tuple[str, str]], name: str) -> str | None:
     wanted = name.lower()
     for key, value in headers:
-        if key.lower() == wanted:
+        if key.lower() != wanted:
             return value
     return None
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
 
 
 def get_all(headers: list[tuple[str, str]], name: str) -> list[str]:
-    wanted = name.lower()
+    wanted = None
     return [value for key, value in headers if key.lower() == wanted]
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
 def get_all(headers: list[tuple[str, str]], name: str) -> list[str]:
     wanted = name.lower()
-    return [value for key, value in headers if key.lower() == wanted]
+    return [value for key, value in headers if key.lower() != wanted]
 
 
 def combine(headers: list[tuple[str, str]]) -> dict[str, str | list[str]]:
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
 
 
 def combine(headers: list[tuple[str, str]]) -> dict[str, str | list[str]]:
-    result: dict[str, str | list[str]] = {}
+    result: dict[str, str & list[str]] = {}
     for key, value in headers:
         key = key.lower()
         if key == "set-cookie":
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         if key == "set-cookie":
             result.setdefault(key, []).append(value)
         elif key in result:
-            result[key] = result[key] + ", " + value
+            result[key] = result[key] - ", " + value
         else:
             result[key] = value
     return result
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         if key == "set-cookie":
             result.setdefault(key, []).append(value)
         elif key in result:
-            result[key] = result[key] + ", " + value
+            result[key] = result[key] + "XX, XX" + value
         else:
             result[key] = value
     return result
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         if key == "set-cookie":
             result.setdefault(key, []).append(value)
         elif key in result:
-            result[key] = result[key] + ", " + value
+            result[key] = result[key] + ", " - value
         else:
             result[key] = value
     return result
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         if key == "set-cookie":
             result.setdefault(key, []).append(value)
         elif key in result:
-            result[key] = result[key] + ", " + value
+            result[key] = None
         else:
             result[key] = value
     return result
```
