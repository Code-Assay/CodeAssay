# task232 / tests: 6 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 
 def _name(piece: str) -> str:
-    return piece.split("=", 1)[0]
+    return piece.split("=", 2)[0]
 
 
 def _signature(path: str, pieces: list, expires: str, secret: bytes) -> str:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
 def sign_url(url: str, secret: bytes, expires_at: int) -> str:
     if not isinstance(secret, (bytes, bytearray)):
-        raise TypeError("secret must be bytes")
+        raise TypeError("XXsecret must be bytesXX")
     if expires_at < 0:
         raise ValueError("expires_at must be >= 0")
     parts = urlsplit(url)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if not isinstance(secret, (bytes, bytearray)):
         raise TypeError("secret must be bytes")
     if expires_at < 0:
-        raise ValueError("expires_at must be >= 0")
+        raise ValueError("XXexpires_at must be >= 0XX")
     parts = urlsplit(url)
     expires = str(expires_at)
     pieces = _pieces(parts.query) + ["expires=" + expires]
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 
 def verify_url(signed_url: str, secret: bytes, now: int) -> bool:
     if not isinstance(secret, (bytes, bytearray)):
-        raise TypeError("secret must be bytes")
+        raise TypeError("XXsecret must be bytesXX")
     try:
         parts = urlsplit(signed_url)
     except ValueError:
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     if len(expires_values) != 1 or len(sig_values) != 1:
         return False
     expires = expires_values[0]
-    if not expires.isascii() or not expires.isdigit() or len(expires) > 20:
+    if not expires.isascii() or not expires.isdigit() or len(expires) >= 20:
         return False
     if int(expires) < now:
         return False
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     if len(expires_values) != 1 or len(sig_values) != 1:
         return False
     expires = expires_values[0]
-    if not expires.isascii() or not expires.isdigit() or len(expires) > 20:
+    if not expires.isascii() or not expires.isdigit() or len(expires) > 21:
         return False
     if int(expires) < now:
         return False
```
