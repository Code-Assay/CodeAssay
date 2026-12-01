# task237 / tests_hidden: 3 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 def _check_hex(value: str) -> str:
     if not isinstance(value, str) or not _HEX64.fullmatch(value):
-        raise ValueError("value must be 64 hex characters")
+        raise ValueError("XXvalue must be 64 hex charactersXX")
     return value.lower()
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
 def generate_chain(seed: bytes, n: int) -> list:
     if not isinstance(seed, (bytes, bytearray)):
-        raise TypeError("seed must be bytes")
+        raise TypeError("XXseed must be bytesXX")
     if n < 1:
         raise ValueError("n must be >= 1")
     chain = [_sha256_hex(bytes(seed))]
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     if not isinstance(seed, (bytes, bytearray)):
         raise TypeError("seed must be bytes")
     if n < 1:
-        raise ValueError("n must be >= 1")
+        raise ValueError("XXn must be >= 1XX")
     chain = [_sha256_hex(bytes(seed))]
     while len(chain) < n:
         chain.append(_sha256_hex(bytes.fromhex(chain[-1])))
```
