# task394 / tests_hidden: 5 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 class AsyncCache:
     def __init__(self, loader, ttl, clock):
         if not callable(loader):
-            raise TypeError("loader must be callable")
+            raise TypeError("XXloader must be callableXX")
         if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
             raise ValueError("ttl must be a positive number")
         self._loader = loader
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     def __init__(self, loader, ttl, clock):
         if not callable(loader):
             raise TypeError("loader must be callable")
-        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
+        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl < 0:
             raise ValueError("ttl must be a positive number")
         self._loader = loader
         self._ttl = ttl
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     def __init__(self, loader, ttl, clock):
         if not callable(loader):
             raise TypeError("loader must be callable")
-        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
+        if isinstance(ttl, bool) and not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
             raise ValueError("ttl must be a positive number")
         self._loader = loader
         self._ttl = ttl
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         if not callable(loader):
             raise TypeError("loader must be callable")
         if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
-            raise ValueError("ttl must be a positive number")
+            raise ValueError("XXttl must be a positive numberXX")
         self._loader = loader
         self._ttl = ttl
         self._clock = clock
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
     async def get(self, key):
         entry = self._entries.get(key)
-        if entry is not None and self._clock() - entry[1] < self._ttl:
+        if entry is not None and self._clock() + entry[1] < self._ttl:
             self._hits += 1
             return entry[0]
         self._misses += 1
```
