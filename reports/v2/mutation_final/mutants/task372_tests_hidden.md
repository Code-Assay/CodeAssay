# task372 / tests_hidden: 15 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 
 def _expected(body: bytes, secret: bytes, timestamp: int) -> str:
-    return hmac.new(bytes(secret), str(timestamp).encode("ascii") + b"." + bytes(body), hashlib.sha256).hexdigest()
+    return hmac.new(bytes(secret), str(timestamp).encode("ascii") + b"XX.XX" + bytes(body), hashlib.sha256).hexdigest()
 
 
 def _check_bytes(value, name: str) -> None:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 def _check_bytes(value, name: str) -> None:
     if not isinstance(value, (bytes, bytearray)):
-        raise TypeError(f"{name} must be bytes")
+        raise TypeError(f"XX{name} must be bytesXX")
 
 
 def sign_webhook(body: bytes, secret: bytes, timestamp: int) -> str:
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def sign_webhook(body: bytes, secret: bytes, timestamp: int) -> str:
-    _check_bytes(body, "body")
+    _check_bytes(body, "XXbodyXX")
     _check_bytes(secret, "secret")
     if isinstance(timestamp, bool) or not isinstance(timestamp, int):
         raise TypeError("timestamp must be an int")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 def sign_webhook(body: bytes, secret: bytes, timestamp: int) -> str:
     _check_bytes(body, "body")
-    _check_bytes(secret, "secret")
+    _check_bytes(secret, "XXsecretXX")
     if isinstance(timestamp, bool) or not isinstance(timestamp, int):
         raise TypeError("timestamp must be an int")
     return f"t={timestamp},v1={_expected(body, secret, timestamp)}"
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     _check_bytes(body, "body")
     _check_bytes(secret, "secret")
     if isinstance(timestamp, bool) or not isinstance(timestamp, int):
-        raise TypeError("timestamp must be an int")
+        raise TypeError("XXtimestamp must be an intXX")
     return f"t={timestamp},v1={_expected(body, secret, timestamp)}"
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
 def verify_webhook(header: str, body: bytes, secret: bytes, now: int, tolerance: int = 300) -> bool:
     if not isinstance(header, str):
-        raise TypeError("header must be a str")
+        raise TypeError("XXheader must be a strXX")
     _check_bytes(body, "body")
     _check_bytes(secret, "secret")
     if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 def verify_webhook(header: str, body: bytes, secret: bytes, now: int, tolerance: int = 300) -> bool:
     if not isinstance(header, str):
         raise TypeError("header must be a str")
-    _check_bytes(body, "body")
+    _check_bytes(body, "XXbodyXX")
     _check_bytes(secret, "secret")
     if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
         raise ValueError("tolerance must be a non-negative int")
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if not isinstance(header, str):
         raise TypeError("header must be a str")
     _check_bytes(body, "body")
-    _check_bytes(secret, "secret")
+    _check_bytes(secret, "XXsecretXX")
     if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
         raise ValueError("tolerance must be a non-negative int")
     timestamp = None
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         raise TypeError("header must be a str")
     _check_bytes(body, "body")
     _check_bytes(secret, "secret")
-    if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
+    if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance <= 0:
         raise ValueError("tolerance must be a non-negative int")
     timestamp = None
     candidates = []
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         raise TypeError("header must be a str")
     _check_bytes(body, "body")
     _check_bytes(secret, "secret")
-    if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
+    if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 1:
         raise ValueError("tolerance must be a non-negative int")
     timestamp = None
     candidates = []
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     _check_bytes(body, "body")
     _check_bytes(secret, "secret")
     if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
-        raise ValueError("tolerance must be a non-negative int")
+        raise ValueError("XXtolerance must be a non-negative intXX")
     timestamp = None
     candidates = []
     for pair in header.split(","):
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     _check_bytes(secret, "secret")
     if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
         raise ValueError("tolerance must be a non-negative int")
-    timestamp = None
+    timestamp = ""
     candidates = []
     for pair in header.split(","):
         key, sep, value = pair.strip().partition("=")
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     for pair in header.split(","):
         key, sep, value = pair.strip().partition("=")
         if not sep:
-            continue
+            break
         key, value = key.strip(), value.strip()
         if key == "t":
             timestamp = value
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
             timestamp = value
         elif key == "v1":
             candidates.append(value)
-    if timestamp is None or not timestamp.isascii() or not timestamp.isdigit() or len(timestamp) > 20:
+    if timestamp is None or not timestamp.isascii() or not timestamp.isdigit() or len(timestamp) >= 20:
         return False
     stamp = int(timestamp)
     if abs(now - stamp) > tolerance:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
             timestamp = value
         elif key == "v1":
             candidates.append(value)
-    if timestamp is None or not timestamp.isascii() or not timestamp.isdigit() or len(timestamp) > 20:
+    if timestamp is None or not timestamp.isascii() or not timestamp.isdigit() or len(timestamp) > 21:
         return False
     stamp = int(timestamp)
     if abs(now - stamp) > tolerance:
```
