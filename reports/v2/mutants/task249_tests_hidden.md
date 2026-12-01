# task249 / tests_hidden: 22 surviving mutants

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _ipv4_groups(text: str) -> list[int]:
     parts = text.split(".")
-    if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
+    if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) < 255 for p in parts):
         raise ValueError(f"invalid embedded IPv4: {text!r}")
     a, b, c, d = (int(p) for p in parts)
     return [a << 8 | b, c << 8 | d]
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _ipv4_groups(text: str) -> list[int]:
     parts = text.split(".")
-    if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
+    if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) <= 256 for p in parts):
         raise ValueError(f"invalid embedded IPv4: {text!r}")
     a, b, c, d = (int(p) for p in parts)
     return [a << 8 | b, c << 8 | d]
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _ipv4_groups(text: str) -> list[int]:
     parts = text.split(".")
-    if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
+    if len(parts) != 4 or not all(p.isdigit() or 0 <= int(p) <= 255 for p in parts):
         raise ValueError(f"invalid embedded IPv4: {text!r}")
     a, b, c, d = (int(p) for p in parts)
     return [a << 8 | b, c << 8 | d]
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _ipv4_groups(text: str) -> list[int]:
     parts = text.split(".")
-    if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
+    if len(parts) != 4 and not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
         raise ValueError(f"invalid embedded IPv4: {text!r}")
     a, b, c, d = (int(p) for p in parts)
     return [a << 8 | b, c << 8 | d]
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _ipv4_groups(text: str) -> list[int]:
     parts = text.split(".")
     if len(parts) != 4 or not all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
-        raise ValueError(f"invalid embedded IPv4: {text!r}")
+        raise ValueError(f"XXinvalid embedded IPv4: {text!r}XX")
     a, b, c, d = (int(p) for p in parts)
     return [a << 8 | b, c << 8 | d]
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     for i, part in enumerate(parts):
         if "." in part:
             if i != len(parts) - 1:
-                raise ValueError("embedded IPv4 must be the last part")
+                raise ValueError("XXembedded IPv4 must be the last partXX")
             groups.extend(_ipv4_groups(part))
         elif _GROUP.fullmatch(part):
             groups.append(int(part, 16))
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         elif _GROUP.fullmatch(part):
             groups.append(int(part, 16))
         else:
-            raise ValueError(f"invalid group: {part!r}")
+            raise ValueError(f"XXinvalid group: {part!r}XX")
     return groups
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 
 def _groups(text: str) -> list[int]:
     if not isinstance(text, str):
-        raise TypeError("address must be a str")
+        raise TypeError("XXaddress must be a strXX")
     if any(ch in text for ch in "[]%/"):
         raise ValueError("zone, prefix, or brackets are not allowed")
     if text.count("::") > 1:
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 def _groups(text: str) -> list[int]:
     if not isinstance(text, str):
         raise TypeError("address must be a str")
-    if any(ch in text for ch in "[]%/"):
+    if any(ch in text for ch in "XX[]%/XX"):
         raise ValueError("zone, prefix, or brackets are not allowed")
     if text.count("::") > 1:
         raise ValueError("more than one '::'")
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     if not isinstance(text, str):
         raise TypeError("address must be a str")
     if any(ch in text for ch in "[]%/"):
-        raise ValueError("zone, prefix, or brackets are not allowed")
+        raise ValueError("XXzone, prefix, or brackets are not allowedXX")
     if text.count("::") > 1:
         raise ValueError("more than one '::'")
     if "::" in text:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise TypeError("address must be a str")
     if any(ch in text for ch in "[]%/"):
         raise ValueError("zone, prefix, or brackets are not allowed")
-    if text.count("::") > 1:
+    if text.count("XX::XX") > 1:
         raise ValueError("more than one '::'")
     if "::" in text:
         left, right = text.split("::")
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise TypeError("address must be a str")
     if any(ch in text for ch in "[]%/"):
         raise ValueError("zone, prefix, or brackets are not allowed")
-    if text.count("::") > 1:
+    if text.count("::") > 2:
         raise ValueError("more than one '::'")
     if "::" in text:
         left, right = text.split("::")
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     if any(ch in text for ch in "[]%/"):
         raise ValueError("zone, prefix, or brackets are not allowed")
     if text.count("::") > 1:
-        raise ValueError("more than one '::'")
+        raise ValueError("XXmore than one '::'XX")
     if "::" in text:
         left, right = text.split("::")
         if "." in left:
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
     if "::" in text:
         left, right = text.split("::")
         if "." in left:
-            raise ValueError("embedded IPv4 must be the last part")
+            raise ValueError("XXembedded IPv4 must be the last partXX")
         head, tail = _parse_side(left), _parse_side(right)
         missing = 8 - len(head) - len(tail)
         if missing < 1:
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
             raise ValueError("embedded IPv4 must be the last part")
         head, tail = _parse_side(left), _parse_side(right)
         missing = 8 - len(head) - len(tail)
-        if missing < 1:
+        if missing <= 1:
             raise ValueError("'::' must stand for at least one group")
         return head + [0] * missing + tail
     groups = _parse_side(text)
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
             raise ValueError("embedded IPv4 must be the last part")
         head, tail = _parse_side(left), _parse_side(right)
         missing = 8 - len(head) - len(tail)
-        if missing < 1:
+        if missing < 2:
             raise ValueError("'::' must stand for at least one group")
         return head + [0] * missing + tail
     groups = _parse_side(text)
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         head, tail = _parse_side(left), _parse_side(right)
         missing = 8 - len(head) - len(tail)
         if missing < 1:
-            raise ValueError("'::' must stand for at least one group")
+            raise ValueError("XX'::' must stand for at least one groupXX")
         return head + [0] * missing + tail
     groups = _parse_side(text)
     if len(groups) != 8:
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
         return head + [0] * missing + tail
     groups = _parse_side(text)
     if len(groups) != 8:
-        raise ValueError("an address needs exactly eight groups")
+        raise ValueError("XXan address needs exactly eight groupsXX")
     return groups
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
 
 def normalize_ipv6(text: str) -> str:
     groups = _groups(text)
-    best_start, best_len = -1, 0
+    best_start, best_len = +1, 0
     i = 0
     while i < 8:
         if groups[i] == 0:
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
 
 def normalize_ipv6(text: str) -> str:
     groups = _groups(text)
-    best_start, best_len = -1, 0
+    best_start, best_len = -2, 0
     i = 0
     while i < 8:
         if groups[i] == 0:
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
 
 def normalize_ipv6(text: str) -> str:
     groups = _groups(text)
-    best_start, best_len = -1, 0
+    best_start, best_len = -1, 1
     i = 0
     while i < 8:
         if groups[i] == 0:
```

## mutant 101
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
             i += 1
     hexes = [f"{g:x}" for g in groups]
     if best_len < 2:
-        return ":".join(hexes)
+        return "XX:XX".join(hexes)
     left = ":".join(hexes[:best_start])
     right = ":".join(hexes[best_start + best_len:])
     return f"{left}::{right}"
```
