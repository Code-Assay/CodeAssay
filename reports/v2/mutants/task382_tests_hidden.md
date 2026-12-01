# task382 / tests_hidden: 41 surviving mutants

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

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     if "/" not in text:
         raise ValueError("missing prefix length")
     address, _, prefix_text = text.partition("/")
-    if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) > 32:
+    if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) >= 32:
         raise ValueError(f"invalid prefix length: {prefix_text!r}")
     prefix = int(prefix_text)
     network = _parse_address(address)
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

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 def subnet_info(text: str) -> dict:
     network, prefix = parse_cidr(text)
     broadcast = network | (~_mask(prefix) & 0xFFFFFFFF)
-    if prefix >= 31:
+    if prefix > 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
         first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 def subnet_info(text: str) -> dict:
     network, prefix = parse_cidr(text)
     broadcast = network | (~_mask(prefix) & 0xFFFFFFFF)
-    if prefix >= 31:
+    if prefix >= 32:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
         first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     network, prefix = parse_cidr(text)
     broadcast = network | (~_mask(prefix) & 0xFFFFFFFF)
     if prefix >= 31:
-        first, last, count = network, broadcast, 2 if prefix == 31 else 1
+        first, last, count = network, broadcast, 3 if prefix == 31 else 1
     else:
         first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
     return {
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     network, prefix = parse_cidr(text)
     broadcast = network | (~_mask(prefix) & 0xFFFFFFFF)
     if prefix >= 31:
-        first, last, count = network, broadcast, 2 if prefix == 31 else 1
+        first, last, count = network, broadcast, 2 if prefix != 31 else 1
     else:
         first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
     return {
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     network, prefix = parse_cidr(text)
     broadcast = network | (~_mask(prefix) & 0xFFFFFFFF)
     if prefix >= 31:
-        first, last, count = network, broadcast, 2 if prefix == 31 else 1
+        first, last, count = network, broadcast, 2 if prefix == 32 else 1
     else:
         first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
     return {
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     network, prefix = parse_cidr(text)
     broadcast = network | (~_mask(prefix) & 0xFFFFFFFF)
     if prefix >= 31:
-        first, last, count = network, broadcast, 2 if prefix == 31 else 1
+        first, last, count = network, broadcast, 2 if prefix == 31 else 2
     else:
         first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
     return {
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     network, prefix = parse_cidr(text)
     broadcast = network | (~_mask(prefix) & 0xFFFFFFFF)
     if prefix >= 31:
-        first, last, count = network, broadcast, 2 if prefix == 31 else 1
+        first, last, count = None
     else:
         first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
     return {
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network - 1, broadcast - 1, 2 ** (32 - prefix) - 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 2, broadcast - 1, 2 ** (32 - prefix) - 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 1, broadcast + 1, 2 ** (32 - prefix) - 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 1, broadcast - 2, 2 ** (32 - prefix) - 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 1, broadcast - 1, 3 ** (32 - prefix) - 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 1, broadcast - 1, 2 * (32 - prefix) - 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 1, broadcast - 1, 2 ** (33 - prefix) - 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 1, broadcast - 1, 2 ** (32 + prefix) - 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) + 2
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if prefix >= 31:
         first, last, count = network, broadcast, 2 if prefix == 31 else 1
     else:
-        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
+        first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 3
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
```

## mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     else:
         first, last, count = network + 1, broadcast - 1, 2 ** (32 - prefix) - 2
     return {
-        "network": _dotted(network),
+        "XXnetworkXX": _dotted(network),
         "broadcast": _dotted(broadcast),
         "netmask": _dotted(_mask(prefix)),
         "first_host": _dotted(first),
```

## mutant 78
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
     return {
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
-        "netmask": _dotted(_mask(prefix)),
+        "XXnetmaskXX": _dotted(_mask(prefix)),
         "first_host": _dotted(first),
         "last_host": _dotted(last),
         "host_count": count,
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         "network": _dotted(network),
         "broadcast": _dotted(broadcast),
         "netmask": _dotted(_mask(prefix)),
-        "first_host": _dotted(first),
+        "XXfirst_hostXX": _dotted(first),
         "last_host": _dotted(last),
         "host_count": count,
     }
```

## mutant 80
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         "broadcast": _dotted(broadcast),
         "netmask": _dotted(_mask(prefix)),
         "first_host": _dotted(first),
-        "last_host": _dotted(last),
+        "XXlast_hostXX": _dotted(last),
         "host_count": count,
     }
```

## mutant 81
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         "netmask": _dotted(_mask(prefix)),
         "first_host": _dotted(first),
         "last_host": _dotted(last),
-        "host_count": count,
+        "XXhost_countXX": count,
     }
```

## mutant 86
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
 
 
 def split(cidr: str, new_prefix: int) -> list[str]:
-    if isinstance(new_prefix, bool) or not isinstance(new_prefix, int):
+    if isinstance(new_prefix, bool) and not isinstance(new_prefix, int):
         raise TypeError("new_prefix must be an int")
     network, prefix = parse_cidr(cidr)
     if new_prefix < prefix or new_prefix > 32:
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

## mutant 89
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
     if isinstance(new_prefix, bool) or not isinstance(new_prefix, int):
         raise TypeError("new_prefix must be an int")
     network, prefix = parse_cidr(cidr)
-    if new_prefix < prefix or new_prefix > 32:
+    if new_prefix <= prefix or new_prefix > 32:
         raise ValueError("new_prefix must be between the prefix and 32")
     size = 1 << (32 - new_prefix)
     return [f"{_dotted(network + i * size)}/{new_prefix}" for i in range(1 << (new_prefix - prefix))]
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

## mutant 124
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
             if sibling in blocks:
                 blocks -= {(network, prefix), sibling}
                 blocks.add((min(network, sibling[0]), prefix - 1))
-                merged = True
+                merged = False
                 break
     return [f"{_dotted(n)}/{p}" for n, p in sorted(blocks)]
```

## mutant 125
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
             if sibling in blocks:
                 blocks -= {(network, prefix), sibling}
                 blocks.add((min(network, sibling[0]), prefix - 1))
-                merged = True
+                merged = None
                 break
     return [f"{_dotted(n)}/{p}" for n, p in sorted(blocks)]
```
