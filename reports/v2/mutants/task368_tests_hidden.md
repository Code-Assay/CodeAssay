# task368 / tests_hidden: 18 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 def _check_key(key: bytes) -> bytes:
     if not isinstance(key, bytes):
-        raise TypeError("key must be bytes")
+        raise TypeError("XXkey must be bytesXX")
     if len(key) < 16:
         raise ValueError("key must be at least 16 bytes")
     return key
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     if not isinstance(key, bytes):
         raise TypeError("key must be bytes")
     if len(key) < 16:
-        raise ValueError("key must be at least 16 bytes")
+        raise ValueError("XXkey must be at least 16 bytesXX")
     return key
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
 def _check_nonce(nonce: bytes) -> bytes:
     if not isinstance(nonce, bytes):
-        raise TypeError("nonce must be bytes")
+        raise TypeError("XXnonce must be bytesXX")
     if len(nonce) != 12:
         raise ValueError("nonce must be exactly 12 bytes")
     return nonce
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     if not isinstance(nonce, bytes):
         raise TypeError("nonce must be bytes")
     if len(nonce) != 12:
-        raise ValueError("nonce must be exactly 12 bytes")
+        raise ValueError("XXnonce must be exactly 12 bytesXX")
     return nonce
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     key = _check_key(key)
     nonce = _check_nonce(nonce)
     if isinstance(length, bool) or not isinstance(length, int) or length < 0:
-        raise ValueError("length must be an int >= 0")
+        raise ValueError("XXlength must be an int >= 0XX")
     out = bytearray()
     counter = 0
     while len(out) < length:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     if isinstance(length, bool) or not isinstance(length, int) or length < 0:
         raise ValueError("length must be an int >= 0")
     out = bytearray()
-    counter = 0
+    counter = 1
     while len(out) < length:
         out += hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
         counter += 1
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         raise ValueError("length must be an int >= 0")
     out = bytearray()
     counter = 0
-    while len(out) < length:
+    while len(out) <= length:
         out += hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
         counter += 1
     return bytes(out[:length])
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     out = bytearray()
     counter = 0
     while len(out) < length:
-        out += hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
+        out = hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
         counter += 1
     return bytes(out[:length])
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     counter = 0
     while len(out) < length:
         out += hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
-        counter += 1
+        counter = 1
     return bytes(out[:length])
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     counter = 0
     while len(out) < length:
         out += hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
-        counter += 1
+        counter -= 1
     return bytes(out[:length])
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     counter = 0
     while len(out) < length:
         out += hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
-        counter += 1
+        counter += 2
     return bytes(out[:length])
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
 
 def encrypt_field(plaintext: str, key: bytes, nonce: bytes) -> str:
     if not isinstance(plaintext, str):
-        raise TypeError("plaintext must be a str")
+        raise TypeError("XXplaintext must be a strXX")
     key = _check_key(key)
     nonce = _check_nonce(nonce)
     data = plaintext.encode("utf-8")
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
 def decrypt_field(token: str, key: bytes, nonce_length: int = 12) -> str:
     key = _check_key(key)
     if isinstance(nonce_length, bool) or not isinstance(nonce_length, int) or nonce_length != 12:
-        raise ValueError("nonce_length must be 12, the only nonce size the keystream accepts")
+        raise ValueError("XXnonce_length must be 12, the only nonce size the keystream acceptsXX")
     try:
         raw = base64.urlsafe_b64decode(token)
     except (ValueError, TypeError):
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
     try:
         raw = base64.urlsafe_b64decode(token)
     except (ValueError, TypeError):
-        raise AuthenticationError("token is not valid base64url") from None
+        raise AuthenticationError("XXtoken is not valid base64urlXX") from None
     if len(raw) < nonce_length + 16:
         raise AuthenticationError("token too short")
     nonce, ciphertext, tag = raw[:nonce_length], raw[nonce_length:-16], raw[-16:]
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         raw = base64.urlsafe_b64decode(token)
     except (ValueError, TypeError):
         raise AuthenticationError("token is not valid base64url") from None
-    if len(raw) < nonce_length + 16:
+    if len(raw) < nonce_length - 16:
         raise AuthenticationError("token too short")
     nonce, ciphertext, tag = raw[:nonce_length], raw[nonce_length:-16], raw[-16:]
     if not hmac.compare_digest(_tag(key, nonce, ciphertext), tag):
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
     except (ValueError, TypeError):
         raise AuthenticationError("token is not valid base64url") from None
     if len(raw) < nonce_length + 16:
-        raise AuthenticationError("token too short")
+        raise AuthenticationError("XXtoken too shortXX")
     nonce, ciphertext, tag = raw[:nonce_length], raw[nonce_length:-16], raw[-16:]
     if not hmac.compare_digest(_tag(key, nonce, ciphertext), tag):
         raise AuthenticationError("authentication failed")
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
         raise AuthenticationError("token too short")
     nonce, ciphertext, tag = raw[:nonce_length], raw[nonce_length:-16], raw[-16:]
     if not hmac.compare_digest(_tag(key, nonce, ciphertext), tag):
-        raise AuthenticationError("authentication failed")
+        raise AuthenticationError("XXauthentication failedXX")
     stream = keystream(key, nonce, len(ciphertext))
     try:
         return bytes(a ^ b for a, b in zip(ciphertext, stream)).decode("utf-8")
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -69,5 +69,5 @@
     try:
         return bytes(a ^ b for a, b in zip(ciphertext, stream)).decode("utf-8")
     except UnicodeDecodeError:
-        raise AuthenticationError("decrypted bytes are not valid UTF-8") from None
+        raise AuthenticationError("XXdecrypted bytes are not valid UTF-8XX") from None
```
