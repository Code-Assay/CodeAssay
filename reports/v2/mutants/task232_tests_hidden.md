# task232 / tests_hidden: 10 surviving mutants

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

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 def sign_url(url: str, secret: bytes, expires_at: int) -> str:
     if not isinstance(secret, (bytes, bytearray)):
         raise TypeError("secret must be bytes")
-    if expires_at < 0:
+    if expires_at <= 0:
         raise ValueError("expires_at must be >= 0")
     parts = urlsplit(url)
     expires = str(expires_at)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 def sign_url(url: str, secret: bytes, expires_at: int) -> str:
     if not isinstance(secret, (bytes, bytearray)):
         raise TypeError("secret must be bytes")
-    if expires_at < 0:
+    if expires_at < 1:
         raise ValueError("expires_at must be >= 0")
     parts = urlsplit(url)
     expires = str(expires_at)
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

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     except ValueError:
         return False
     pieces = _pieces(parts.query)
-    expires_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "expires"]
+    expires_values = [p.split("=", 2)[1] for p in pieces if "=" in p and _name(p) == "expires"]
     sig_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "sig"]
     if len(expires_values) != 1 or len(sig_values) != 1:
         return False
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         return False
     pieces = _pieces(parts.query)
     expires_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "expires"]
-    sig_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "sig"]
+    sig_values = [p.split("=", 2)[1] for p in pieces if "=" in p and _name(p) == "sig"]
     if len(expires_values) != 1 or len(sig_values) != 1:
         return False
     expires = expires_values[0]
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     pieces = _pieces(parts.query)
     expires_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "expires"]
     sig_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "sig"]
-    if len(expires_values) != 1 or len(sig_values) != 1:
+    if len(expires_values) != 1 and len(sig_values) != 1:
         return False
     expires = expires_values[0]
     if not expires.isascii() or not expires.isdigit():
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     expires_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "expires"]
     sig_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "sig"]
     if len(expires_values) != 1 or len(sig_values) != 1:
-        return False
+        return True
     expires = expires_values[0]
     if not expires.isascii() or not expires.isdigit():
         return False
```
