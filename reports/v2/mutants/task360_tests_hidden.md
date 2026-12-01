# task360 / tests_hidden: 18 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 
 def _b64(raw: bytes) -> str:
-    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
+    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("XX=XX")
 
 
 def _unb64(text: str) -> bytes:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
 def _unb64(text: str) -> bytes:
     try:
-        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
+        return base64.urlsafe_b64decode(text + "=" * (+len(text) % 4))
     except (ValueError, TypeError):
         raise BadSignature("malformed base64url") from None
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     try:
         return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
     except (ValueError, TypeError):
-        raise BadSignature("malformed base64url") from None
+        raise BadSignature("XXmalformed base64urlXX") from None
 
 
 def _check(secret, now, max_age) -> None:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
 
 def _check(secret, now, max_age) -> None:
     if not isinstance(secret, bytes):
-        raise TypeError("secret must be bytes")
+        raise TypeError("XXsecret must be bytesXX")
     if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
         raise ValueError("now must be an int between 0 and 2**64 - 1")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 def _check(secret, now, max_age) -> None:
     if not isinstance(secret, bytes):
         raise TypeError("secret must be bytes")
-    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
+    if isinstance(now, bool) or not isinstance(now, int) or not 1 <= now < 2 ** 64:
         raise ValueError("now must be an int between 0 and 2**64 - 1")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
         raise ValueError("max_age must be a non-negative int")
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 def _check(secret, now, max_age) -> None:
     if not isinstance(secret, bytes):
         raise TypeError("secret must be bytes")
-    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
+    if isinstance(now, bool) or not isinstance(now, int) or not 0 < now < 2 ** 64:
         raise ValueError("now must be an int between 0 and 2**64 - 1")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
         raise ValueError("max_age must be a non-negative int")
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 def _check(secret, now, max_age) -> None:
     if not isinstance(secret, bytes):
         raise TypeError("secret must be bytes")
-    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
+    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now <= 2 ** 64:
         raise ValueError("now must be an int between 0 and 2**64 - 1")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
         raise ValueError("max_age must be a non-negative int")
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 def _check(secret, now, max_age) -> None:
     if not isinstance(secret, bytes):
         raise TypeError("secret must be bytes")
-    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
+    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 3 ** 64:
         raise ValueError("now must be an int between 0 and 2**64 - 1")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
         raise ValueError("max_age must be a non-negative int")
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 def _check(secret, now, max_age) -> None:
     if not isinstance(secret, bytes):
         raise TypeError("secret must be bytes")
-    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
+    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 65:
         raise ValueError("now must be an int between 0 and 2**64 - 1")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
         raise ValueError("max_age must be a non-negative int")
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 def _check(secret, now, max_age) -> None:
     if not isinstance(secret, bytes):
         raise TypeError("secret must be bytes")
-    if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
+    if isinstance(now, bool) and not isinstance(now, int) or not 0 <= now < 2 ** 64:
         raise ValueError("now must be an int between 0 and 2**64 - 1")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
         raise ValueError("max_age must be a non-negative int")
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if not isinstance(secret, bytes):
         raise TypeError("secret must be bytes")
     if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
-        raise ValueError("now must be an int between 0 and 2**64 - 1")
+        raise ValueError("XXnow must be an int between 0 and 2**64 - 1XX")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
         raise ValueError("max_age must be a non-negative int")
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     if isinstance(now, bool) or not isinstance(now, int) or not 0 <= now < 2 ** 64:
         raise ValueError("now must be an int between 0 and 2**64 - 1")
     if max_age is not None and (isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0):
-        raise ValueError("max_age must be a non-negative int")
+        raise ValueError("XXmax_age must be a non-negative intXX")
 
 
 def _signature(secret: bytes, body: str) -> str:
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
 def sign_cookie(value: str, secret: bytes, now: int, max_age=None) -> str:
     _check(secret, now, max_age)
     if not isinstance(value, str):
-        raise TypeError("value must be a str")
+        raise TypeError("XXvalue must be a strXX")
     body = _b64(value.encode("utf-8")) + "." + _b64(struct.pack(">Q", now))
     return body + "." + _signature(secret, body)
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def unsign_cookie(cookie: str, secret: bytes, now: int, max_age=None) -> str:
     _check(secret, now, max_age)
     if not isinstance(cookie, str):
-        raise TypeError("cookie must be a str")
+        raise TypeError("XXcookie must be a strXX")
     parts = cookie.split(".")
     if len(parts) != 3:
         raise BadSignature("cookie must have three parts")
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         raise TypeError("cookie must be a str")
     parts = cookie.split(".")
     if len(parts) != 3:
-        raise BadSignature("cookie must have three parts")
+        raise BadSignature("XXcookie must have three partsXX")
     body = parts[0] + "." + parts[1]
     value_raw, stamp_raw = _unb64(parts[0]), _unb64(parts[1])
     _unb64(parts[2])
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
     value_raw, stamp_raw = _unb64(parts[0]), _unb64(parts[1])
     _unb64(parts[2])
     if len(stamp_raw) != 8:
-        raise BadSignature("malformed timestamp")
+        raise BadSignature("XXmalformed timestampXX")
     if not hmac.compare_digest(_signature(secret, body), parts[2]):
         raise BadSignature("signature mismatch")
     timestamp = struct.unpack(">Q", stamp_raw)[0]
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -57,7 +57,7 @@
     if len(stamp_raw) != 8:
         raise BadSignature("malformed timestamp")
     if not hmac.compare_digest(_signature(secret, body), parts[2]):
-        raise BadSignature("signature mismatch")
+        raise BadSignature("XXsignature mismatchXX")
     timestamp = struct.unpack(">Q", stamp_raw)[0]
     if max_age is not None and now - timestamp > max_age:
         raise ExpiredSignature("cookie expired")
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,6 +60,6 @@
         raise BadSignature("signature mismatch")
     timestamp = struct.unpack(">Q", stamp_raw)[0]
     if max_age is not None and now - timestamp > max_age:
-        raise ExpiredSignature("cookie expired")
+        raise ExpiredSignature("XXcookie expiredXX")
     return value_raw.decode("utf-8")
```
