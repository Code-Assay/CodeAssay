# task371 / tests: 4 surviving mutants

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
