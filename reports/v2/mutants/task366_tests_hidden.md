# task366 / tests_hidden: 20 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
 
 def _b64(raw: bytes) -> str:
-    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
+    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("XX=XX")
 
 
 def _unb64(text: str) -> bytes:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 def _unb64(text: str) -> bytes:
     try:
-        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
+        return base64.urlsafe_b64decode(text + "=" * (+len(text) % 4))
     except (ValueError, TypeError):
         raise InvalidGrant("malformed base64url") from None
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 def _unb64(text: str) -> bytes:
     try:
-        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
+        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 5))
     except (ValueError, TypeError):
         raise InvalidGrant("malformed base64url") from None
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     try:
         return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
     except (ValueError, TypeError):
-        raise InvalidGrant("malformed base64url") from None
+        raise InvalidGrant("XXmalformed base64urlXX") from None
 
 
 class GrantStore:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
 class GrantStore:
     def __init__(self, secret: bytes) -> None:
         if not isinstance(secret, (bytes, bytearray)):
-            raise TypeError("secret must be bytes")
+            raise TypeError("XXsecret must be bytesXX")
         if not secret:
             raise ValueError("secret must not be empty")
         self._secret = bytes(secret)
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         if not isinstance(secret, (bytes, bytearray)):
             raise TypeError("secret must be bytes")
         if not secret:
-            raise ValueError("secret must not be empty")
+            raise ValueError("XXsecret must not be emptyXX")
         self._secret = bytes(secret)
         self._revoked: set = set()
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
 
     def issue(self, subject: str, scope: list, expires_at: int, rng=None) -> str:
         if not isinstance(subject, str) or not subject:
-            raise ValueError("subject must be a non-empty str")
+            raise ValueError("XXsubject must be a non-empty strXX")
         if not isinstance(scope, list) or any(not isinstance(s, str) or not s for s in scope):
             raise ValueError("scope must be a list of non-empty str")
         if isinstance(expires_at, bool) or not isinstance(expires_at, int):
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
         if not isinstance(subject, str) or not subject:
             raise ValueError("subject must be a non-empty str")
         if not isinstance(scope, list) or any(not isinstance(s, str) or not s for s in scope):
-            raise ValueError("scope must be a list of non-empty str")
+            raise ValueError("XXscope must be a list of non-empty strXX")
         if isinstance(expires_at, bool) or not isinstance(expires_at, int):
             raise TypeError("expires_at must be an int")
         jti = (rng or secrets.token_bytes)(16).hex()
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         if not isinstance(scope, list) or any(not isinstance(s, str) or not s for s in scope):
             raise ValueError("scope must be a list of non-empty str")
         if isinstance(expires_at, bool) or not isinstance(expires_at, int):
-            raise TypeError("expires_at must be an int")
+            raise TypeError("XXexpires_at must be an intXX")
         jti = (rng or secrets.token_bytes)(16).hex()
         payload = {"sub": subject, "scope": list(scope), "exp": expires_at, "jti": jti}
         encoded = _b64(json.dumps(payload, sort_keys=True).encode("utf-8"))
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
             raise TypeError("expires_at must be an int")
         jti = (rng or secrets.token_bytes)(16).hex()
         payload = {"sub": subject, "scope": list(scope), "exp": expires_at, "jti": jti}
-        encoded = _b64(json.dumps(payload, sort_keys=True).encode("utf-8"))
+        encoded = _b64(json.dumps(payload, sort_keys=False).encode("utf-8"))
         return encoded + "." + self._sign(encoded)
 
     def check(self, grant: str, scope_needed: str, now: int) -> dict:
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -57,7 +57,7 @@
 
     def check(self, grant: str, scope_needed: str, now: int) -> dict:
         if not isinstance(grant, str) or grant.count(".") != 1:
-            raise InvalidGrant("grant must have two parts")
+            raise InvalidGrant("XXgrant must have two partsXX")
         encoded, signature = grant.split(".")
         for part in (encoded, signature):
             if not _B64URL.fullmatch(part):
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
         encoded, signature = grant.split(".")
         for part in (encoded, signature):
             if not _B64URL.fullmatch(part):
-                raise InvalidGrant("malformed base64url")
+                raise InvalidGrant("XXmalformed base64urlXX")
         _unb64(signature)
         if not hmac.compare_digest(self._sign(encoded), signature):
             raise InvalidGrant("signature mismatch")
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
                 raise InvalidGrant("malformed base64url")
         _unb64(signature)
         if not hmac.compare_digest(self._sign(encoded), signature):
-            raise InvalidGrant("signature mismatch")
+            raise InvalidGrant("XXsignature mismatchXX")
         try:
             payload = json.loads(_unb64(encoded).decode("utf-8"))
         except (ValueError, UnicodeDecodeError):
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -68,7 +68,7 @@
         try:
             payload = json.loads(_unb64(encoded).decode("utf-8"))
         except (ValueError, UnicodeDecodeError):
-            raise InvalidGrant("malformed payload") from None
+            raise InvalidGrant("XXmalformed payloadXX") from None
         if not isinstance(payload, dict) or set(payload) != {"sub", "scope", "exp", "jti"}:
             raise InvalidGrant("payload must hold sub, scope, exp, and jti")
         if (not isinstance(payload["sub"], str) or not isinstance(payload["jti"], str)
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -69,7 +69,7 @@
             payload = json.loads(_unb64(encoded).decode("utf-8"))
         except (ValueError, UnicodeDecodeError):
             raise InvalidGrant("malformed payload") from None
-        if not isinstance(payload, dict) or set(payload) != {"sub", "scope", "exp", "jti"}:
+        if not isinstance(payload, dict) and set(payload) != {"sub", "scope", "exp", "jti"}:
             raise InvalidGrant("payload must hold sub, scope, exp, and jti")
         if (not isinstance(payload["sub"], str) or not isinstance(payload["jti"], str)
                 or isinstance(payload["exp"], bool) or not isinstance(payload["exp"], int)
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
         except (ValueError, UnicodeDecodeError):
             raise InvalidGrant("malformed payload") from None
         if not isinstance(payload, dict) or set(payload) != {"sub", "scope", "exp", "jti"}:
-            raise InvalidGrant("payload must hold sub, scope, exp, and jti")
+            raise InvalidGrant("XXpayload must hold sub, scope, exp, and jtiXX")
         if (not isinstance(payload["sub"], str) or not isinstance(payload["jti"], str)
                 or isinstance(payload["exp"], bool) or not isinstance(payload["exp"], int)
                 or not isinstance(payload["scope"], list)
```

## mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
                 or isinstance(payload["exp"], bool) or not isinstance(payload["exp"], int)
                 or not isinstance(payload["scope"], list)
                 or any(not isinstance(s, str) for s in payload["scope"])):
-            raise InvalidGrant("payload fields have the wrong types")
+            raise InvalidGrant("XXpayload fields have the wrong typesXX")
         if payload["jti"] in self._revoked:
             raise InvalidGrant("grant revoked")
         if payload["exp"] <= now:
```

## mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -77,7 +77,7 @@
                 or any(not isinstance(s, str) for s in payload["scope"])):
             raise InvalidGrant("payload fields have the wrong types")
         if payload["jti"] in self._revoked:
-            raise InvalidGrant("grant revoked")
+            raise InvalidGrant("XXgrant revokedXX")
         if payload["exp"] <= now:
             raise ExpiredGrant("grant expired")
         if scope_needed not in payload["scope"]:
```

## mutant 88
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,7 +79,7 @@
         if payload["jti"] in self._revoked:
             raise InvalidGrant("grant revoked")
         if payload["exp"] <= now:
-            raise ExpiredGrant("grant expired")
+            raise ExpiredGrant("XXgrant expiredXX")
         if scope_needed not in payload["scope"]:
             raise InsufficientScope(f"scope {scope_needed!r} not granted")
         return payload
```

## mutant 91
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,7 +81,7 @@
         if payload["exp"] <= now:
             raise ExpiredGrant("grant expired")
         if scope_needed not in payload["scope"]:
-            raise InsufficientScope(f"scope {scope_needed!r} not granted")
+            raise InsufficientScope(f"XXscope {scope_needed!r} not grantedXX")
         return payload
 
     def revoke(self, jti: str) -> None:
```
