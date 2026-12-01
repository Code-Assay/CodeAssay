# task380 / tests_hidden: 29 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def parse_request_line(line: bytes) -> dict:
     if not isinstance(line, bytes):
-        raise TypeError("request line must be bytes")
+        raise TypeError("XXrequest line must be bytesXX")
     if not line.endswith(b"\r\n"):
         raise ValueError("request line must end with CRLF")
     try:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     if not isinstance(line, bytes):
         raise TypeError("request line must be bytes")
     if not line.endswith(b"\r\n"):
-        raise ValueError("request line must end with CRLF")
+        raise ValueError("XXrequest line must end with CRLFXX")
     try:
         text = bytes(line[:-2]).decode("ascii")
     except UnicodeDecodeError as exc:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     try:
         text = bytes(line[:-2]).decode("ascii")
     except UnicodeDecodeError as exc:
-        raise ValueError("request line must be ASCII") from exc
+        raise ValueError("XXrequest line must be ASCIIXX") from exc
     parts = text.split(" ")
     if len(parts) != 3:
         raise ValueError("request line must have exactly three parts")
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         raise ValueError("request line must be ASCII") from exc
     parts = text.split(" ")
     if len(parts) != 3:
-        raise ValueError("request line must have exactly three parts")
+        raise ValueError("XXrequest line must have exactly three partsXX")
     method, target, version = parts
     if not _METHOD.fullmatch(method):
         raise ValueError(f"invalid method: {method!r}")
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         raise ValueError("request line must have exactly three parts")
     method, target, version = parts
     if not _METHOD.fullmatch(method):
-        raise ValueError(f"invalid method: {method!r}")
+        raise ValueError(f"XXinvalid method: {method!r}XX")
     if target == "" or any(ch.isspace() for ch in target):
         raise ValueError(f"invalid request target: {target!r}")
     if version not in _VERSIONS:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     method, target, version = parts
     if not _METHOD.fullmatch(method):
         raise ValueError(f"invalid method: {method!r}")
-    if target == "" or any(ch.isspace() for ch in target):
+    if target == "XXXX" or any(ch.isspace() for ch in target):
         raise ValueError(f"invalid request target: {target!r}")
     if version not in _VERSIONS:
         raise ValueError(f"unsupported version: {version!r}")
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     if not _METHOD.fullmatch(method):
         raise ValueError(f"invalid method: {method!r}")
     if target == "" or any(ch.isspace() for ch in target):
-        raise ValueError(f"invalid request target: {target!r}")
+        raise ValueError(f"XXinvalid request target: {target!r}XX")
     if version not in _VERSIONS:
         raise ValueError(f"unsupported version: {version!r}")
     return {"method": method, "target": target, "version": version}
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     if target == "" or any(ch.isspace() for ch in target):
         raise ValueError(f"invalid request target: {target!r}")
     if version not in _VERSIONS:
-        raise ValueError(f"unsupported version: {version!r}")
+        raise ValueError(f"XXunsupported version: {version!r}XX")
     return {"method": method, "target": target, "version": version}
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         rest, _, fragment = target.partition("#")
         path, _, query = rest.partition("?")
         return {"path": path, "query": query, "fragment": fragment}
-    if target.startswith("http://") or target.startswith("https://"):
+    if target.startswith("XXhttp://XX") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         rest, _, fragment = target.partition("#")
         path, _, query = rest.partition("?")
         return {"path": path, "query": query, "fragment": fragment}
-    if target.startswith("http://") or target.startswith("https://"):
+    if target.startswith("http://") or target.startswith("XXhttps://XX"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         rest, _, fragment = target.partition("#")
         path, _, query = rest.partition("?")
         return {"path": path, "query": query, "fragment": fragment}
-    if target.startswith("http://") or target.startswith("https://"):
+    if target.startswith("http://") and target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         path, _, query = rest.partition("?")
         return {"path": path, "query": query, "fragment": fragment}
     if target.startswith("http://") or target.startswith("https://"):
-        return {"absolute": target}
+        return {"XXabsoluteXX": target}
     host, sep, port = target.partition(":")
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         return {"path": path, "query": query, "fragment": fragment}
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
-    host, sep, port = target.partition(":")
+    host, sep, port = target.partition("XX:XX")
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         return {"path": path, "query": query, "fragment": fragment}
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
-    host, sep, port = target.partition(":")
+    host, sep, port = None
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
-    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
+    if  sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
-    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
+    if not sep or host != "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
-    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
+    if not sep or host == "XXXX" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
-    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
+    if not sep or host == "" or "XX:XX" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
-    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
+    if not sep or host == "" or ":" not in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
-    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
+    if not sep or host == "" or ":" in port or  port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
-    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
+    if not sep or host == "" or ":" in port or not port.isdigit() or  port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if target.startswith("http://") or target.startswith("https://"):
         return {"absolute": target}
     host, sep, port = target.partition(":")
-    if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
+    if not sep and host == "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         return {"absolute": target}
     host, sep, port = target.partition(":")
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
-        raise ValueError(f"invalid request target: {target!r}")
+        raise ValueError(f"XXinvalid request target: {target!r}XX")
     number = int(port)
     if number > 65535:
         raise ValueError(f"port out of range: {port!r}")
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
     host, sep, port = target.partition(":")
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
-    number = int(port)
+    number = None
     if number > 65535:
         raise ValueError(f"port out of range: {port!r}")
     return {"host": host, "port": number}
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
-    if number > 65535:
+    if number >= 65535:
         raise ValueError(f"port out of range: {port!r}")
     return {"host": host, "port": number}
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     if not sep or host == "" or ":" in port or not port.isdigit() or not port.isascii():
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
-    if number > 65535:
+    if number > 65536:
         raise ValueError(f"port out of range: {port!r}")
     return {"host": host, "port": number}
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,6 +40,6 @@
         raise ValueError(f"invalid request target: {target!r}")
     number = int(port)
     if number > 65535:
-        raise ValueError(f"port out of range: {port!r}")
+        raise ValueError(f"XXport out of range: {port!r}XX")
     return {"host": host, "port": number}
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,5 +41,5 @@
     number = int(port)
     if number > 65535:
         raise ValueError(f"port out of range: {port!r}")
-    return {"host": host, "port": number}
+    return {"XXhostXX": host, "port": number}
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,5 +41,5 @@
     number = int(port)
     if number > 65535:
         raise ValueError(f"port out of range: {port!r}")
-    return {"host": host, "port": number}
+    return {"host": host, "XXportXX": number}
```
