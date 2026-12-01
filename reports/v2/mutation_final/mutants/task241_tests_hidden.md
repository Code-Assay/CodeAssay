# task241 / tests_hidden: 8 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def _leaf_hash(leaf: bytes) -> bytes:
     if not isinstance(leaf, bytes):
-        raise TypeError("leaves must be bytes")
+        raise TypeError("XXleaves must be bytesXX")
     return hashlib.sha256(b"\x00" + leaf).digest()
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 
 def _levels(leaves: list[bytes]) -> list[list[bytes]]:
     if not leaves:
-        raise ValueError("leaves must not be empty")
+        raise ValueError("XXleaves must not be emptyXX")
     level = [_leaf_hash(leaf) for leaf in leaves]
     levels = [level]
     while len(level) > 1:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
 
 def merkle_proof(leaves: list[bytes], index: int) -> list[tuple[str, str]]:
     levels = _levels(leaves)
-    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(leaves):
+    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index <= len(leaves):
         raise IndexError("leaf index out of range")
     proof = []
     for level in levels[:-1]:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
 
 def merkle_proof(leaves: list[bytes], index: int) -> list[tuple[str, str]]:
     levels = _levels(leaves)
-    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(leaves):
+    if not isinstance(index, int) and isinstance(index, bool) or not 0 <= index < len(leaves):
         raise IndexError("leaf index out of range")
     proof = []
     for level in levels[:-1]:
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 def merkle_proof(leaves: list[bytes], index: int) -> list[tuple[str, str]]:
     levels = _levels(leaves)
     if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(leaves):
-        raise IndexError("leaf index out of range")
+        raise IndexError("XXleaf index out of rangeXX")
     proof = []
     for level in levels[:-1]:
         sibling = index ^ 1
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     proof = []
     for level in levels[:-1]:
         sibling = index ^ 1
-        side = "L" if sibling < index else "R"
+        side = "L" if sibling <= index else "R"
         proof.append((level[sibling].hex(), side))
         index //= 2
     return proof
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
     current = _leaf_hash(leaf)
     for sibling_hex, side in proof:
         if side not in ("L", "R"):
-            raise ValueError("side must be 'L' or 'R'")
+            raise ValueError("XXside must be 'L' or 'R'XX")
         if not isinstance(sibling_hex, str) or not _HEX64.fullmatch(sibling_hex):
             raise ValueError("sibling must be 64 hex characters")
         sibling = bytes.fromhex(sibling_hex)
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         if side not in ("L", "R"):
             raise ValueError("side must be 'L' or 'R'")
         if not isinstance(sibling_hex, str) or not _HEX64.fullmatch(sibling_hex):
-            raise ValueError("sibling must be 64 hex characters")
+            raise ValueError("XXsibling must be 64 hex charactersXX")
         sibling = bytes.fromhex(sibling_hex)
         current = _node_hash(sibling, current) if side == "L" else _node_hash(current, sibling)
     return current.hex() == root_hex
```
