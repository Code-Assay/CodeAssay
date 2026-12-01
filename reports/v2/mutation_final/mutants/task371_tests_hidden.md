# task371 / tests_hidden: 8 surviving mutants

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 def _bit(name: str) -> int:
     if name not in PERMISSIONS:
-        raise ValueError(f"unknown permission: {name!r}")
+        raise ValueError(f"XXunknown permission: {name!r}XX")
     return PERMISSIONS[name]
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
 
 def _check_mask(mask: int) -> int:
-    if isinstance(mask, bool) or not isinstance(mask, int) or mask < 0 or mask & ~_ALL:
+    if isinstance(mask, bool) and not isinstance(mask, int) or mask < 0 or mask & ~_ALL:
         raise ValueError(f"invalid mask: {mask!r}")
     return mask
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 def _check_mask(mask: int) -> int:
     if isinstance(mask, bool) or not isinstance(mask, int) or mask < 0 or mask & ~_ALL:
-        raise ValueError(f"invalid mask: {mask!r}")
+        raise ValueError(f"XXinvalid mask: {mask!r}XX")
     return mask
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 
 
 def encode(names: list) -> int:
-    mask = 0
+    mask = 1
     for name in names:
         mask |= _bit(name)
     return mask
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
 
 def parse(text: str) -> int:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     lowered = text.strip().lower()
     if lowered == "none":
         return 0
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
     if not isinstance(text, str):
         raise TypeError("text must be a str")
     lowered = text.strip().lower()
-    if lowered == "none":
+    if lowered == "XXnoneXX":
         return 0
     if lowered == "all":
         return _ALL
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
         raise TypeError("text must be a str")
     lowered = text.strip().lower()
     if lowered == "none":
-        return 0
+        return 1
     if lowered == "all":
         return _ALL
     names = [item.strip() for item in lowered.split(",")]
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,6 +53,6 @@
         return _ALL
     names = [item.strip() for item in lowered.split(",")]
     if any(not name for name in names):
-        raise ValueError("empty permission name")
+        raise ValueError("XXempty permission nameXX")
     return encode(names)
```
