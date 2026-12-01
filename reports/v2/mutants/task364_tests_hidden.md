# task364 / tests_hidden: 10 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         self._retired: set = set()
 
     def add_key(self, version: int, secret: bytes) -> None:
-        if isinstance(version, bool) or not isinstance(version, int) or not 1 <= version <= 0xFFFFFFFF:
+        if isinstance(version, bool) or not isinstance(version, int) or not 1 <= version < 0xFFFFFFFF:
             raise ValueError("version must be an int from 1 to 2**32 - 1")
         if version in self._keys:
             raise ValueError(f"version {version} already registered")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         self._retired: set = set()
 
     def add_key(self, version: int, secret: bytes) -> None:
-        if isinstance(version, bool) or not isinstance(version, int) or not 1 <= version <= 0xFFFFFFFF:
+        if isinstance(version, bool) or not isinstance(version, int) or not 1 <= version <= 4294967296:
             raise ValueError("version must be an int from 1 to 2**32 - 1")
         if version in self._keys:
             raise ValueError(f"version {version} already registered")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
     def add_key(self, version: int, secret: bytes) -> None:
         if isinstance(version, bool) or not isinstance(version, int) or not 1 <= version <= 0xFFFFFFFF:
-            raise ValueError("version must be an int from 1 to 2**32 - 1")
+            raise ValueError("XXversion must be an int from 1 to 2**32 - 1XX")
         if version in self._keys:
             raise ValueError(f"version {version} already registered")
         if not isinstance(secret, (bytes, bytearray)):
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         if isinstance(version, bool) or not isinstance(version, int) or not 1 <= version <= 0xFFFFFFFF:
             raise ValueError("version must be an int from 1 to 2**32 - 1")
         if version in self._keys:
-            raise ValueError(f"version {version} already registered")
+            raise ValueError(f"XXversion {version} already registeredXX")
         if not isinstance(secret, (bytes, bytearray)):
             raise TypeError("secret must be bytes")
         if not secret:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if version in self._keys:
             raise ValueError(f"version {version} already registered")
         if not isinstance(secret, (bytes, bytearray)):
-            raise TypeError("secret must be bytes")
+            raise TypeError("XXsecret must be bytesXX")
         if not secret:
             raise ValueError("secret must not be empty")
         self._keys[version] = bytes(secret)
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         if not isinstance(secret, (bytes, bytearray)):
             raise TypeError("secret must be bytes")
         if not secret:
-            raise ValueError("secret must not be empty")
+            raise ValueError("XXsecret must not be emptyXX")
         self._keys[version] = bytes(secret)
 
     def rotate(self, version: int, secret: bytes) -> None:
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
     def current(self) -> int:
         active = self.active_versions()
         if not active:
-            raise RuntimeError("no active key")
+            raise RuntimeError("XXno active keyXX")
         return active[-1]
 
     def _mac(self, version: int, message: bytes) -> bytes:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
 
     def sign(self, message: bytes) -> bytes:
         if not isinstance(message, (bytes, bytearray)):
-            raise TypeError("message must be bytes")
+            raise TypeError("XXmessage must be bytesXX")
         version = self.current()
         return struct.pack(">I", version) + self._mac(version, bytes(message))
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         return struct.pack(">I", version) + self._mac(version, bytes(message))
 
     def verify(self, message: bytes, signature: bytes) -> bool:
-        if not isinstance(message, (bytes, bytearray)) or not isinstance(signature, (bytes, bytearray)):
+        if not isinstance(message, (bytes, bytearray)) and not isinstance(signature, (bytes, bytearray)):
             raise TypeError("message and signature must be bytes")
         signature = bytes(signature)
         if len(signature) < 36:
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
 
     def verify(self, message: bytes, signature: bytes) -> bool:
         if not isinstance(message, (bytes, bytearray)) or not isinstance(signature, (bytes, bytearray)):
-            raise TypeError("message and signature must be bytes")
+            raise TypeError("XXmessage and signature must be bytesXX")
         signature = bytes(signature)
         if len(signature) < 36:
             return False
```
