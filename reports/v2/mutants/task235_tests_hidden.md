# task235 / tests_hidden: 18 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
 
 def _b64encode(data: bytes) -> str:
-    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")
+    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("XX=XX")
 
 
 def _b64decode(text: str) -> bytes:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 
 def _b64decode(text: str) -> bytes:
     if not _B64URL_RE.fullmatch(text):
-        raise InvalidTokenError("invalid base64url")
+        raise InvalidTokenError("XXinvalid base64urlXX")
     try:
         return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
     except ValueError as exc:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     if not _B64URL_RE.fullmatch(text):
         raise InvalidTokenError("invalid base64url")
     try:
-        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
+        return base64.urlsafe_b64decode(text + "=" * (+len(text) % 4))
     except ValueError as exc:
         raise InvalidTokenError("invalid base64url") from exc
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     try:
         return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
     except ValueError as exc:
-        raise InvalidTokenError("invalid base64url") from exc
+        raise InvalidTokenError("XXinvalid base64urlXX") from exc
 
 
 def _json_dict(part: str) -> dict:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     try:
         obj = json.loads(_b64decode(part).decode("utf-8"))
     except (ValueError, UnicodeDecodeError) as exc:
-        raise InvalidTokenError("invalid JSON") from exc
+        raise InvalidTokenError("XXinvalid JSONXX") from exc
     if not isinstance(obj, dict):
         raise InvalidTokenError("JSON object required")
     return obj
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     except (ValueError, UnicodeDecodeError) as exc:
         raise InvalidTokenError("invalid JSON") from exc
     if not isinstance(obj, dict):
-        raise InvalidTokenError("JSON object required")
+        raise InvalidTokenError("XXJSON object requiredXX")
     return obj
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
 
 def jwt_encode(payload: dict, secret: bytes) -> str:
     if not isinstance(secret, (bytes, bytearray)):
-        raise TypeError("secret must be bytes")
+        raise TypeError("XXsecret must be bytesXX")
     header = {"alg": "HS256", "typ": "JWT"}
     signing_input = _b64encode(_dumps(header)) + "." + _b64encode(_dumps(payload))
     return signing_input + "." + _sign(signing_input, secret)
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
 
 def jwt_decode(token: str, secret: bytes, now: int) -> dict:
     if not isinstance(secret, (bytes, bytearray)):
-        raise TypeError("secret must be bytes")
+        raise TypeError("XXsecret must be bytesXX")
     parts = token.split(".") if isinstance(token, str) else []
     if len(parts) != 3:
         raise InvalidTokenError("token must have three parts")
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
         raise TypeError("secret must be bytes")
     parts = token.split(".") if isinstance(token, str) else []
     if len(parts) != 3:
-        raise InvalidTokenError("token must have three parts")
+        raise InvalidTokenError("XXtoken must have three partsXX")
     for part in parts:
         if not _B64URL_RE.fullmatch(part):
             raise InvalidTokenError("invalid base64url")
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
         raise InvalidTokenError("token must have three parts")
     for part in parts:
         if not _B64URL_RE.fullmatch(part):
-            raise InvalidTokenError("invalid base64url")
+            raise InvalidTokenError("XXinvalid base64urlXX")
     header = _json_dict(parts[0])
     if header.get("alg") != "HS256":
         raise InvalidTokenError("unsupported alg")
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -68,7 +68,7 @@
             raise InvalidTokenError("invalid base64url")
     header = _json_dict(parts[0])
     if header.get("alg") != "HS256":
-        raise InvalidTokenError("unsupported alg")
+        raise InvalidTokenError("XXunsupported algXX")
     expected = _sign(parts[0] + "." + parts[1], secret)
     if not hmac.compare_digest(expected, parts[2]):
         raise InvalidTokenError("signature mismatch")
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -71,7 +71,7 @@
         raise InvalidTokenError("unsupported alg")
     expected = _sign(parts[0] + "." + parts[1], secret)
     if not hmac.compare_digest(expected, parts[2]):
-        raise InvalidTokenError("signature mismatch")
+        raise InvalidTokenError("XXsignature mismatchXX")
     payload = _json_dict(parts[1])
     for claim in ("exp", "nbf"):
         if claim in payload and (isinstance(payload[claim], bool) or not isinstance(payload[claim], (int, float))):
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -73,7 +73,7 @@
     if not hmac.compare_digest(expected, parts[2]):
         raise InvalidTokenError("signature mismatch")
     payload = _json_dict(parts[1])
-    for claim in ("exp", "nbf"):
+    for claim in ("XXexpXX", "nbf"):
         if claim in payload and (isinstance(payload[claim], bool) or not isinstance(payload[claim], (int, float))):
             raise InvalidTokenError(f"{claim} must be a number")
     if "exp" in payload and payload["exp"] < now:
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -73,7 +73,7 @@
     if not hmac.compare_digest(expected, parts[2]):
         raise InvalidTokenError("signature mismatch")
     payload = _json_dict(parts[1])
-    for claim in ("exp", "nbf"):
+    for claim in ("exp", "XXnbfXX"):
         if claim in payload and (isinstance(payload[claim], bool) or not isinstance(payload[claim], (int, float))):
             raise InvalidTokenError(f"{claim} must be a number")
     if "exp" in payload and payload["exp"] < now:
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -74,7 +74,7 @@
         raise InvalidTokenError("signature mismatch")
     payload = _json_dict(parts[1])
     for claim in ("exp", "nbf"):
-        if claim in payload and (isinstance(payload[claim], bool) or not isinstance(payload[claim], (int, float))):
+        if claim in payload and (isinstance(payload[claim], bool) and not isinstance(payload[claim], (int, float))):
             raise InvalidTokenError(f"{claim} must be a number")
     if "exp" in payload and payload["exp"] < now:
         raise ExpiredTokenError("token expired")
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
     payload = _json_dict(parts[1])
     for claim in ("exp", "nbf"):
         if claim in payload and (isinstance(payload[claim], bool) or not isinstance(payload[claim], (int, float))):
-            raise InvalidTokenError(f"{claim} must be a number")
+            raise InvalidTokenError(f"XX{claim} must be a numberXX")
     if "exp" in payload and payload["exp"] < now:
         raise ExpiredTokenError("token expired")
     if "nbf" in payload and payload["nbf"] > now:
```

## mutant 77
```diff
--- src/solution.py
+++ src/solution.py
@@ -77,7 +77,7 @@
         if claim in payload and (isinstance(payload[claim], bool) or not isinstance(payload[claim], (int, float))):
             raise InvalidTokenError(f"{claim} must be a number")
     if "exp" in payload and payload["exp"] < now:
-        raise ExpiredTokenError("token expired")
+        raise ExpiredTokenError("XXtoken expiredXX")
     if "nbf" in payload and payload["nbf"] > now:
         raise InvalidTokenError("token not yet valid")
     return payload
```

## mutant 83
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,6 +79,6 @@
     if "exp" in payload and payload["exp"] < now:
         raise ExpiredTokenError("token expired")
     if "nbf" in payload and payload["nbf"] > now:
-        raise InvalidTokenError("token not yet valid")
+        raise InvalidTokenError("XXtoken not yet validXX")
     return payload
```
