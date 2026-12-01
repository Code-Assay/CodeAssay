# task251 / tests_hidden: 15 surviving mutants

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     headers: dict[str, str] = {}
     for line in block.split(CRLF):
         if not line:
-            continue
+            break
         name, sep, value = line.decode("latin-1").partition(":")
         if not sep:
             raise ValueError(f"header line without colon: {line!r}")
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
             continue
         name, sep, value = line.decode("latin-1").partition(":")
         if not sep:
-            raise ValueError(f"header line without colon: {line!r}")
+            raise ValueError(f"XXheader line without colon: {line!r}XX")
         headers[name.strip().lower()] = value.strip()
     return headers
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
     headers = _headers(head)
     disposition = headers.get("content-disposition")
     if disposition is None:
-        raise ValueError("part without Content-Disposition")
+        raise ValueError("XXpart without Content-DispositionXX")
     kind, params = _params(disposition)
     if kind != "form-data" or "name" not in params:
         raise ValueError("Content-Disposition must be form-data with a name")
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
     if disposition is None:
         raise ValueError("part without Content-Disposition")
     kind, params = _params(disposition)
-    if kind != "form-data" or "name" not in params:
+    if kind != "form-data" and "name" not in params:
         raise ValueError("Content-Disposition must be form-data with a name")
     return {
         "name": params["name"],
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         raise ValueError("part without Content-Disposition")
     kind, params = _params(disposition)
     if kind != "form-data" or "name" not in params:
-        raise ValueError("Content-Disposition must be form-data with a name")
+        raise ValueError("XXContent-Disposition must be form-data with a nameXX")
     return {
         "name": params["name"],
         "filename": params.get("filename"),
```

## mutant 77
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
     while True:
         i = body.find(delim, pos)
         if i < 0:
-            return -1, False
+            return +1, False
         if i == 0 or body[i - 2:i] == CRLF:
             after = body[i + len(delim):i + len(delim) + 2]
             if after == b"--":
```

## mutant 78
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
     while True:
         i = body.find(delim, pos)
         if i < 0:
-            return -1, False
+            return -2, False
         if i == 0 or body[i - 2:i] == CRLF:
             after = body[i + len(delim):i + len(delim) + 2]
             if after == b"--":
```

## mutant 96
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
                 return i, True
             if after == CRLF:
                 return i, False
-        pos = i + 1
+        pos = i - 1
 
 
 def parse_multipart(body: bytes, boundary: str) -> list[dict]:
```

## mutant 97
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
                 return i, True
             if after == CRLF:
                 return i, False
-        pos = i + 1
+        pos = i + 2
 
 
 def parse_multipart(body: bytes, boundary: str) -> list[dict]:
```

## mutant 98
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
                 return i, True
             if after == CRLF:
                 return i, False
-        pos = i + 1
+        pos = None
 
 
 def parse_multipart(body: bytes, boundary: str) -> list[dict]:
```

## mutant 100
```diff
--- src/solution.py
+++ src/solution.py
@@ -77,7 +77,7 @@
 
 def parse_multipart(body: bytes, boundary: str) -> list[dict]:
     if not isinstance(body, bytes):
-        raise TypeError("body must be bytes")
+        raise TypeError("XXbody must be bytesXX")
     if not isinstance(boundary, str) or not 1 <= len(boundary) <= 70:
         raise ValueError("boundary must be 1 to 70 characters")
     delim = b"--" + boundary.encode()
```

## mutant 108
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,7 +79,7 @@
     if not isinstance(body, bytes):
         raise TypeError("body must be bytes")
     if not isinstance(boundary, str) or not 1 <= len(boundary) <= 70:
-        raise ValueError("boundary must be 1 to 70 characters")
+        raise ValueError("XXboundary must be 1 to 70 charactersXX")
     delim = b"--" + boundary.encode()
     parts = []
     pos, closing = _next_delimiter(body, delim, 0)
```

## mutant 124
```diff
--- src/solution.py
+++ src/solution.py
@@ -86,7 +86,7 @@
     while pos >= 0 and not closing:
         start = pos + len(delim) + 2
         nxt, closing = _next_delimiter(body, delim, start)
-        if nxt < 0:
+        if nxt <= 0:
             break
         parts.append(_part(body[start:nxt - 2]))
         pos = nxt
```

## mutant 125
```diff
--- src/solution.py
+++ src/solution.py
@@ -86,7 +86,7 @@
     while pos >= 0 and not closing:
         start = pos + len(delim) + 2
         nxt, closing = _next_delimiter(body, delim, start)
-        if nxt < 0:
+        if nxt < 1:
             break
         parts.append(_part(body[start:nxt - 2]))
         pos = nxt
```

## mutant 134
```diff
--- src/solution.py
+++ src/solution.py
@@ -91,6 +91,6 @@
         parts.append(_part(body[start:nxt - 2]))
         pos = nxt
     if pos < 0 or not closing:
-        raise ValueError("missing closing delimiter")
+        raise ValueError("XXmissing closing delimiterXX")
     return parts
```
