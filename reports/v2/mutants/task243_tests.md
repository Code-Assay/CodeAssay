# task243 / tests: 8 surviving mutants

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
