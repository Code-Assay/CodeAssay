# task307 / tests_hidden: 11 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 def parse_semver(text: str) -> tuple:
     if not isinstance(text, str):
-        raise TypeError("version must be a str")
+        raise TypeError("XXversion must be a strXX")
     m = _SEMVER.fullmatch(text)
     if m is None:
         raise ValueError(f"invalid semantic version: {text!r}")
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         raise TypeError("version must be a str")
     m = _SEMVER.fullmatch(text)
     if m is None:
-        raise ValueError(f"invalid semantic version: {text!r}")
+        raise ValueError(f"XXinvalid semantic version: {text!r}XX")
     major, minor, patch, pre, build = m.groups()
     prerelease = []
     for ident in (pre.split(".") if pre else []):
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     prerelease = []
     for ident in (pre.split(".") if pre else []):
         if ident.isdigit():
-            if len(ident) > 1 and ident[0] == "0":
+            if len(ident) >= 1 and ident[0] == "0":
                 raise ValueError(f"numeric identifier with leading zero: {ident!r}")
             prerelease.append(int(ident))
         else:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     for ident in (pre.split(".") if pre else []):
         if ident.isdigit():
             if len(ident) > 1 and ident[0] == "0":
-                raise ValueError(f"numeric identifier with leading zero: {ident!r}")
+                raise ValueError(f"XXnumeric identifier with leading zero: {ident!r}XX")
             prerelease.append(int(ident))
         else:
             prerelease.append(ident)
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         if x == y:
             continue
         if isinstance(x, int) and isinstance(y, int):
-            return -1 if x < y else 1
+            return -1 if x <= y else 1
         if isinstance(x, int):
             return -1
         if isinstance(y, int):
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
             return -1
         if isinstance(y, int):
             return 1
-        return -1 if x < y else 1
+        return -1 if x <= y else 1
     return (len(a) > len(b)) - (len(a) < len(b))
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def compare(a: str, b: str) -> int:
     pa, pb = parse_semver(a), parse_semver(b)
     if pa[:3] != pb[:3]:
-        return -1 if pa[:3] < pb[:3] else 1
+        return -2 if pa[:3] < pb[:3] else 1
     return _cmp_pre(pa[3], pb[3])
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def compare(a: str, b: str) -> int:
     pa, pb = parse_semver(a), parse_semver(b)
     if pa[:3] != pb[:3]:
-        return -1 if pa[:3] < pb[:3] else 1
+        return -1 if pa[:4] < pb[:3] else 1
     return _cmp_pre(pa[3], pb[3])
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def compare(a: str, b: str) -> int:
     pa, pb = parse_semver(a), parse_semver(b)
     if pa[:3] != pb[:3]:
-        return -1 if pa[:3] < pb[:3] else 1
+        return -1 if pa[:3] <= pb[:3] else 1
     return _cmp_pre(pa[3], pb[3])
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def compare(a: str, b: str) -> int:
     pa, pb = parse_semver(a), parse_semver(b)
     if pa[:3] != pb[:3]:
-        return -1 if pa[:3] < pb[:3] else 1
+        return -1 if pa[:3] < pb[:4] else 1
     return _cmp_pre(pa[3], pb[3])
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def compare(a: str, b: str) -> int:
     pa, pb = parse_semver(a), parse_semver(b)
     if pa[:3] != pb[:3]:
-        return -1 if pa[:3] < pb[:3] else 1
+        return -1 if pa[:3] < pb[:3] else 2
     return _cmp_pre(pa[3], pb[3])
```
