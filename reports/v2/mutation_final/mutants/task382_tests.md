# task382 / tests: 14 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _parse_address(text: str) -> int:
     parts = text.split(".")
     if len(parts) != 4:
-        raise ValueError(f"invalid IPv4 address: {text!r}")
+        raise ValueError(f"XXinvalid IPv4 address: {text!r}XX")
     value = 0
     for part in parts:
         if not _NUMBER.fullmatch(part) or int(part) > 255:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
     value = 0
     for part in parts:
         if not _NUMBER.fullmatch(part) or int(part) > 255:
-            raise ValueError(f"invalid octet: {part!r}")
+            raise ValueError(f"XXinvalid octet: {part!r}XX")
         value = (value << 8) | int(part)
     return value
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
 
 def parse_cidr(text: str) -> tuple[int, int]:
     if not isinstance(text, str):
-        raise TypeError("cidr must be a str")
+        raise TypeError("XXcidr must be a strXX")
     if "/" not in text:
         raise ValueError("missing prefix length")
     address, _, prefix_text = text.partition("/")
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if not isinstance(text, str):
         raise TypeError("cidr must be a str")
     if "/" not in text:
-        raise ValueError("missing prefix length")
+        raise ValueError("XXmissing prefix lengthXX")
     address, _, prefix_text = text.partition("/")
     if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) > 32:
         raise ValueError(f"invalid prefix length: {prefix_text!r}")
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     if "/" not in text:
         raise ValueError("missing prefix length")
     address, _, prefix_text = text.partition("/")
-    if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) > 32:
+    if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) > 33:
         raise ValueError(f"invalid prefix length: {prefix_text!r}")
     prefix = int(prefix_text)
     network = _parse_address(address)
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         raise ValueError("missing prefix length")
     address, _, prefix_text = text.partition("/")
     if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) > 32:
-        raise ValueError(f"invalid prefix length: {prefix_text!r}")
+        raise ValueError(f"XXinvalid prefix length: {prefix_text!r}XX")
     prefix = int(prefix_text)
     network = _parse_address(address)
     if network & ~_mask(prefix) & 0xFFFFFFFF:
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     prefix = int(prefix_text)
     network = _parse_address(address)
     if network & ~_mask(prefix) & 0xFFFFFFFF:
-        raise ValueError("host bits are set")
+        raise ValueError("XXhost bits are setXX")
     return network, prefix
```

## mutant 87
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
 
 def split(cidr: str, new_prefix: int) -> list[str]:
     if isinstance(new_prefix, bool) or not isinstance(new_prefix, int):
-        raise TypeError("new_prefix must be an int")
+        raise TypeError("XXnew_prefix must be an intXX")
     network, prefix = parse_cidr(cidr)
     if new_prefix < prefix or new_prefix > 32:
         raise ValueError("new_prefix must be between the prefix and 32")
```

## mutant 91
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
     if isinstance(new_prefix, bool) or not isinstance(new_prefix, int):
         raise TypeError("new_prefix must be an int")
     network, prefix = parse_cidr(cidr)
-    if new_prefix < prefix or new_prefix > 32:
+    if new_prefix < prefix or new_prefix > 33:
         raise ValueError("new_prefix must be between the prefix and 32")
     size = 1 << (32 - new_prefix)
     return [f"{_dotted(network + i * size)}/{new_prefix}" for i in range(1 << (new_prefix - prefix))]
```

## mutant 92
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
     if isinstance(new_prefix, bool) or not isinstance(new_prefix, int):
         raise TypeError("new_prefix must be an int")
     network, prefix = parse_cidr(cidr)
-    if new_prefix < prefix or new_prefix > 32:
+    if new_prefix < prefix and new_prefix > 32:
         raise ValueError("new_prefix must be between the prefix and 32")
     size = 1 << (32 - new_prefix)
     return [f"{_dotted(network + i * size)}/{new_prefix}" for i in range(1 << (new_prefix - prefix))]
```

## mutant 93
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
         raise TypeError("new_prefix must be an int")
     network, prefix = parse_cidr(cidr)
     if new_prefix < prefix or new_prefix > 32:
-        raise ValueError("new_prefix must be between the prefix and 32")
+        raise ValueError("XXnew_prefix must be between the prefix and 32XX")
     size = 1 << (32 - new_prefix)
     return [f"{_dotted(network + i * size)}/{new_prefix}" for i in range(1 << (new_prefix - prefix))]
```

## mutant 109
```diff
--- src/solution.py
+++ src/solution.py
@@ -74,7 +74,7 @@
     blocks = {parse_cidr(c) for c in cidrs}
     merged = True
     while merged:
-        merged = False
+        merged = None
         for network, prefix in sorted(blocks):
             sibling = (network ^ (1 << (32 - prefix)), prefix) if prefix > 0 else None
             if sibling in blocks:
```

## mutant 115
```diff
--- src/solution.py
+++ src/solution.py
@@ -76,7 +76,7 @@
     while merged:
         merged = False
         for network, prefix in sorted(blocks):
-            sibling = (network ^ (1 << (32 - prefix)), prefix) if prefix > 0 else None
+            sibling = (network ^ (1 << (32 - prefix)), prefix) if prefix >= 0 else None
             if sibling in blocks:
                 blocks -= {(network, prefix), sibling}
                 blocks.add((min(network, sibling[0]), prefix - 1))
```

## mutant 126
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,6 +81,6 @@
                 blocks -= {(network, prefix), sibling}
                 blocks.add((min(network, sibling[0]), prefix - 1))
                 merged = True
-                break
+                continue
     return [f"{_dotted(n)}/{p}" for n, p in sorted(blocks)]
```
