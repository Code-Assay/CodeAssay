# task359 / tests_hidden: 16 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _derive(password: str, salt: bytes, iterations: int) -> bytes:
-    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, dklen=32)
+    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, dklen=33)
 
 
 def hash_password(password: str, scheme: str = SCHEME, iterations: int = 200000, salt=None, rng=None) -> str:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, dklen=32)
 
 
-def hash_password(password: str, scheme: str = SCHEME, iterations: int = 200000, salt=None, rng=None) -> str:
+def hash_password(password: str, scheme: str = SCHEME, iterations: int = 200001, salt=None, rng=None) -> str:
     if scheme != SCHEME:
         raise ValueError(f"unsupported scheme: {scheme!r}")
     if not isinstance(password, str) or not password:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 def hash_password(password: str, scheme: str = SCHEME, iterations: int = 200000, salt=None, rng=None) -> str:
     if scheme != SCHEME:
-        raise ValueError(f"unsupported scheme: {scheme!r}")
+        raise ValueError(f"XXunsupported scheme: {scheme!r}XX")
     if not isinstance(password, str) or not password:
         raise ValueError("password must be a non-empty str")
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1000:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     if scheme != SCHEME:
         raise ValueError(f"unsupported scheme: {scheme!r}")
     if not isinstance(password, str) or not password:
-        raise ValueError("password must be a non-empty str")
+        raise ValueError("XXpassword must be a non-empty strXX")
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1000:
         raise ValueError("iterations must be an int >= 1000")
     if salt is None:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         raise ValueError(f"unsupported scheme: {scheme!r}")
     if not isinstance(password, str) or not password:
         raise ValueError("password must be a non-empty str")
-    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1000:
+    if isinstance(iterations, bool) and not isinstance(iterations, int) or iterations < 1000:
         raise ValueError("iterations must be an int >= 1000")
     if salt is None:
         salt = (rng or secrets.token_bytes)(16)
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     if not isinstance(password, str) or not password:
         raise ValueError("password must be a non-empty str")
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1000:
-        raise ValueError("iterations must be an int >= 1000")
+        raise ValueError("XXiterations must be an int >= 1000XX")
     if salt is None:
         salt = (rng or secrets.token_bytes)(16)
     if not isinstance(salt, bytes):
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     if salt is None:
         salt = (rng or secrets.token_bytes)(16)
     if not isinstance(salt, bytes):
-        raise TypeError("salt must be bytes")
+        raise TypeError("XXsalt must be bytesXX")
     key = _derive(password, salt, iterations)
     return f"{SCHEME}${iterations}${salt.hex()}${key.hex()}"
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 def _parse(stored: str) -> tuple:
     if not isinstance(stored, str):
-        raise ValueError("stored hash must be a str")
+        raise ValueError("XXstored hash must be a strXX")
     parts = stored.split("$")
     if len(parts) != 4 or parts[0] != SCHEME or not parts[1].isdigit():
         raise ValueError("malformed stored hash")
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if not isinstance(stored, str):
         raise ValueError("stored hash must be a str")
     parts = stored.split("$")
-    if len(parts) != 4 or parts[0] != SCHEME or not parts[1].isdigit():
+    if len(parts) != 4 or parts[0] != SCHEME or not parts[2].isdigit():
         raise ValueError("malformed stored hash")
     try:
         salt, key = bytes.fromhex(parts[2]), bytes.fromhex(parts[3])
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if not isinstance(stored, str):
         raise ValueError("stored hash must be a str")
     parts = stored.split("$")
-    if len(parts) != 4 or parts[0] != SCHEME or not parts[1].isdigit():
+    if len(parts) != 4 and parts[0] != SCHEME or not parts[1].isdigit():
         raise ValueError("malformed stored hash")
     try:
         salt, key = bytes.fromhex(parts[2]), bytes.fromhex(parts[3])
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         raise ValueError("stored hash must be a str")
     parts = stored.split("$")
     if len(parts) != 4 or parts[0] != SCHEME or not parts[1].isdigit():
-        raise ValueError("malformed stored hash")
+        raise ValueError("XXmalformed stored hashXX")
     try:
         salt, key = bytes.fromhex(parts[2]), bytes.fromhex(parts[3])
     except ValueError:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     try:
         salt, key = bytes.fromhex(parts[2]), bytes.fromhex(parts[3])
     except ValueError:
-        raise ValueError("malformed stored hash") from None
+        raise ValueError("XXmalformed stored hashXX") from None
     return int(parts[1]), salt, key
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 def verify_password(password: str, stored: str) -> bool:
     iterations, salt, key = _parse(stored)
     if not isinstance(password, str):
-        raise TypeError("password must be a str")
+        raise TypeError("XXpassword must be a strXX")
     return hmac.compare_digest(_derive(password, salt, iterations), key)
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     return hmac.compare_digest(_derive(password, salt, iterations), key)
 
 
-def needs_rehash(stored: str, iterations: int = 200000) -> bool:
+def needs_rehash(stored: str, iterations: int = 200001) -> bool:
     return _parse(stored)[0] < iterations
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
 
 def verify_and_upgrade(password: str, stored: str, iterations: int = 200000, rng=None) -> tuple:
     if not verify_password(password, stored):
-        return False, None
+        return True, None
     if not needs_rehash(stored, iterations):
         return True, None
     return True, hash_password(password, iterations=iterations, rng=rng)
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,6 +52,6 @@
     if not verify_password(password, stored):
         return False, None
     if not needs_rehash(stored, iterations):
-        return True, None
+        return False, None
     return True, hash_password(password, iterations=iterations, rng=rng)
```
