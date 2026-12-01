# task243 / tests_hidden: 27 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 INT_DIRECTIVES = {"max-age", "s-maxage", "stale-while-revalidate"}
-FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "public", "immutable"}
+FLAG_DIRECTIVES = {"XXno-cacheXX", "no-store", "must-revalidate", "private", "public", "immutable"}
 
 
 def parse_cache_control(value: str) -> dict:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 INT_DIRECTIVES = {"max-age", "s-maxage", "stale-while-revalidate"}
-FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "public", "immutable"}
+FLAG_DIRECTIVES = {"no-cache", "XXno-storeXX", "must-revalidate", "private", "public", "immutable"}
 
 
 def parse_cache_control(value: str) -> dict:
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 INT_DIRECTIVES = {"max-age", "s-maxage", "stale-while-revalidate"}
-FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "public", "immutable"}
+FLAG_DIRECTIVES = {"no-cache", "no-store", "XXmust-revalidateXX", "private", "public", "immutable"}
 
 
 def parse_cache_control(value: str) -> dict:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 INT_DIRECTIVES = {"max-age", "s-maxage", "stale-while-revalidate"}
-FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "public", "immutable"}
+FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "XXpublicXX", "immutable"}
 
 
 def parse_cache_control(value: str) -> dict:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 INT_DIRECTIVES = {"max-age", "s-maxage", "stale-while-revalidate"}
-FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "public", "immutable"}
+FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "public", "XXimmutableXX"}
 
 
 def parse_cache_control(value: str) -> dict:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 def parse_cache_control(value: str) -> dict:
     if not isinstance(value, str):
-        raise TypeError("header value must be a str")
+        raise TypeError("XXheader value must be a strXX")
     directives: dict = {}
     for item in value.split(","):
         item = item.strip()
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     for item in value.split(","):
         item = item.strip()
         if not item:
-            continue
+            break
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
-        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
+        if len(raw) > 2 and raw[0] == raw[-1] == '"':
             raw = raw[1:-1]
         if name in directives:
             continue
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
-        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
+        if len(raw) >= 3 and raw[0] == raw[-1] == '"':
             raw = raw[1:-1]
         if name in directives:
             continue
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
-        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
+        if len(raw) >= 2 and raw[1] == raw[-1] == '"':
             raw = raw[1:-1]
         if name in directives:
             continue
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
-        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
+        if len(raw) >= 2 and raw[0] != raw[-1] == '"':
             raw = raw[1:-1]
         if name in directives:
             continue
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
-        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
+        if len(raw) >= 2 and raw[0] == raw[+1] == '"':
             raw = raw[1:-1]
         if name in directives:
             continue
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
-        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
+        if len(raw) >= 2 and raw[0] == raw[-2] == '"':
             raw = raw[1:-1]
         if name in directives:
             continue
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
-        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
+        if len(raw) >= 2 and raw[0] == raw[-1] != '"':
             raw = raw[1:-1]
         if name in directives:
             continue
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         name, sep, raw = item.partition("=")
         name = name.strip().lower()
         raw = raw.strip()
-        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
+        if len(raw) >= 2 and raw[0] == raw[-1] == 'XX"XX':
             raw = raw[1:-1]
         if name in directives:
             continue
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         name = name.strip().lower()
         raw = raw.strip()
         if len(raw) >= 2 and raw[0] == raw[-1] == '"':
-            raw = raw[1:-1]
+            raw = raw[2:-1]
         if name in directives:
             continue
         if name in INT_DIRECTIVES:
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         name = name.strip().lower()
         raw = raw.strip()
         if len(raw) >= 2 and raw[0] == raw[-1] == '"':
-            raw = raw[1:-1]
+            raw = raw[1:+1]
         if name in directives:
             continue
         if name in INT_DIRECTIVES:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         name = name.strip().lower()
         raw = raw.strip()
         if len(raw) >= 2 and raw[0] == raw[-1] == '"':
-            raw = raw[1:-1]
+            raw = raw[1:-2]
         if name in directives:
             continue
         if name in INT_DIRECTIVES:
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         name = name.strip().lower()
         raw = raw.strip()
         if len(raw) >= 2 and raw[0] == raw[-1] == '"':
-            raw = raw[1:-1]
+            raw = None
         if name in directives:
             continue
         if name in INT_DIRECTIVES:
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if len(raw) >= 2 and raw[0] == raw[-1] == '"':
             raw = raw[1:-1]
         if name in directives:
-            continue
+            break
         if name in INT_DIRECTIVES:
             if not sep or not raw.isdigit():
                 raise ValueError(f"{name} needs a non-negative integer value")
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
             continue
         if name in INT_DIRECTIVES:
             if not sep or not raw.isdigit():
-                raise ValueError(f"{name} needs a non-negative integer value")
+                raise ValueError(f"XX{name} needs a non-negative integer valueXX")
             directives[name] = int(raw)
         elif name in FLAG_DIRECTIVES or not sep:
             directives[name] = True
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             if not sep or not raw.isdigit():
                 raise ValueError(f"{name} needs a non-negative integer value")
             directives[name] = int(raw)
-        elif name in FLAG_DIRECTIVES or not sep:
+        elif name in FLAG_DIRECTIVES or  sep:
             directives[name] = True
         else:
             directives[name] = raw
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         elif name in FLAG_DIRECTIVES or not sep:
             directives[name] = True
         else:
-            directives[name] = raw
+            directives[name] = None
     return directives
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 
 def is_fresh(directives: dict, age_seconds: int, shared: bool = False) -> bool:
     if not isinstance(age_seconds, int) or isinstance(age_seconds, bool) or age_seconds < 0:
-        raise ValueError("age_seconds must be a non-negative int")
+        raise ValueError("XXage_seconds must be a non-negative intXX")
     if "no-store" in directives or "no-cache" in directives:
         return False
     if shared and "s-maxage" in directives:
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise ValueError("age_seconds must be a non-negative int")
     if "no-store" in directives or "no-cache" in directives:
         return False
-    if shared and "s-maxage" in directives:
+    if shared and "XXs-maxageXX" in directives:
         lifetime = directives["s-maxage"]
     else:
         lifetime = directives.get("max-age")
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     if "no-store" in directives or "no-cache" in directives:
         return False
     if shared and "s-maxage" in directives:
-        lifetime = directives["s-maxage"]
+        lifetime = directives["XXs-maxageXX"]
     else:
         lifetime = directives.get("max-age")
     if lifetime is None:
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     if "no-store" in directives or "no-cache" in directives:
         return False
     if shared and "s-maxage" in directives:
-        lifetime = directives["s-maxage"]
+        lifetime = None
     else:
         lifetime = directives.get("max-age")
     if lifetime is None:
```
