# task395 / tests_hidden: 11 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 
 def _job(url: str, fetch, retries: int):
-    last = None
+    last = ""
     for _ in range(retries + 1):
         try:
             return fetch(url)
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     return last
 
 
-def download_all(urls: list, fetch, workers: int, retries: int = 2) -> dict:
+def download_all(urls: list, fetch, workers: int, retries: int = 3) -> dict:
     if not isinstance(urls, list) or any(not isinstance(u, str) for u in urls):
         raise TypeError("urls must be a list of str")
     if not callable(fetch):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def download_all(urls: list, fetch, workers: int, retries: int = 2) -> dict:
-    if not isinstance(urls, list) or any(not isinstance(u, str) for u in urls):
+    if not isinstance(urls, list) and any(not isinstance(u, str) for u in urls):
         raise TypeError("urls must be a list of str")
     if not callable(fetch):
         raise TypeError("fetch must be callable")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 def download_all(urls: list, fetch, workers: int, retries: int = 2) -> dict:
     if not isinstance(urls, list) or any(not isinstance(u, str) for u in urls):
-        raise TypeError("urls must be a list of str")
+        raise TypeError("XXurls must be a list of strXX")
     if not callable(fetch):
         raise TypeError("fetch must be callable")
     if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     if not isinstance(urls, list) or any(not isinstance(u, str) for u in urls):
         raise TypeError("urls must be a list of str")
     if not callable(fetch):
-        raise TypeError("fetch must be callable")
+        raise TypeError("XXfetch must be callableXX")
     if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
         raise ValueError("workers must be an int >= 1")
     if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         raise TypeError("urls must be a list of str")
     if not callable(fetch):
         raise TypeError("fetch must be callable")
-    if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
+    if isinstance(workers, bool) and not isinstance(workers, int) or workers < 1:
         raise ValueError("workers must be an int >= 1")
     if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
         raise ValueError("retries must be an int >= 0")
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     if not callable(fetch):
         raise TypeError("fetch must be callable")
     if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
-        raise ValueError("workers must be an int >= 1")
+        raise ValueError("XXworkers must be an int >= 1XX")
     if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
         raise ValueError("retries must be an int >= 0")
     distinct = list(dict.fromkeys(urls))
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         raise TypeError("fetch must be callable")
     if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
         raise ValueError("workers must be an int >= 1")
-    if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
+    if isinstance(retries, bool) or not isinstance(retries, int) or retries <= 0:
         raise ValueError("retries must be an int >= 0")
     distinct = list(dict.fromkeys(urls))
     if not distinct:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         raise TypeError("fetch must be callable")
     if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
         raise ValueError("workers must be an int >= 1")
-    if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
+    if isinstance(retries, bool) or not isinstance(retries, int) or retries < 1:
         raise ValueError("retries must be an int >= 0")
     distinct = list(dict.fromkeys(urls))
     if not distinct:
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         raise TypeError("fetch must be callable")
     if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
         raise ValueError("workers must be an int >= 1")
-    if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
+    if isinstance(retries, bool) and not isinstance(retries, int) or retries < 0:
         raise ValueError("retries must be an int >= 0")
     distinct = list(dict.fromkeys(urls))
     if not distinct:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
         raise ValueError("workers must be an int >= 1")
     if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
-        raise ValueError("retries must be an int >= 0")
+        raise ValueError("XXretries must be an int >= 0XX")
     distinct = list(dict.fromkeys(urls))
     if not distinct:
         return {}
```
