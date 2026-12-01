# task374 / tests: 9 surviving mutants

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
