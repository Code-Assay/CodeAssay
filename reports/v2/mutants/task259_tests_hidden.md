# task259 / tests_hidden: 10 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 
 async def retry_async(fn, attempts, base_delay, factor=2.0, max_delay=None,
                       jitter=None, retry_on=(Exception,), sleep=asyncio.sleep):
-    if isinstance(attempts, bool) or not isinstance(attempts, int):
+    if isinstance(attempts, bool) and not isinstance(attempts, int):
         raise TypeError("attempts must be an int")
     if attempts < 1:
         raise ValueError("attempts must be >= 1")
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 async def retry_async(fn, attempts, base_delay, factor=2.0, max_delay=None,
                       jitter=None, retry_on=(Exception,), sleep=asyncio.sleep):
     if isinstance(attempts, bool) or not isinstance(attempts, int):
-        raise TypeError("attempts must be an int")
+        raise TypeError("XXattempts must be an intXX")
     if attempts < 1:
         raise ValueError("attempts must be >= 1")
     if base_delay < 0:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     if isinstance(attempts, bool) or not isinstance(attempts, int):
         raise TypeError("attempts must be an int")
     if attempts < 1:
-        raise ValueError("attempts must be >= 1")
+        raise ValueError("XXattempts must be >= 1XX")
     if base_delay < 0:
         raise ValueError("base_delay must be >= 0")
     if factor < 1:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         raise TypeError("attempts must be an int")
     if attempts < 1:
         raise ValueError("attempts must be >= 1")
-    if base_delay < 0:
+    if base_delay <= 0:
         raise ValueError("base_delay must be >= 0")
     if factor < 1:
         raise ValueError("factor must be >= 1")
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     if attempts < 1:
         raise ValueError("attempts must be >= 1")
     if base_delay < 0:
-        raise ValueError("base_delay must be >= 0")
+        raise ValueError("XXbase_delay must be >= 0XX")
     if factor < 1:
         raise ValueError("factor must be >= 1")
     delays = []
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         raise ValueError("attempts must be >= 1")
     if base_delay < 0:
         raise ValueError("base_delay must be >= 0")
-    if factor < 1:
+    if factor <= 1:
         raise ValueError("factor must be >= 1")
     delays = []
     raw = float(base_delay)  # base_delay * factor ** (i - 1), grown step by step so a cap
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         raise ValueError("attempts must be >= 1")
     if base_delay < 0:
         raise ValueError("base_delay must be >= 0")
-    if factor < 1:
+    if factor < 2:
         raise ValueError("factor must be >= 1")
     delays = []
     raw = float(base_delay)  # base_delay * factor ** (i - 1), grown step by step so a cap
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     if base_delay < 0:
         raise ValueError("base_delay must be >= 0")
     if factor < 1:
-        raise ValueError("factor must be >= 1")
+        raise ValueError("XXfactor must be >= 1XX")
     delays = []
     raw = float(base_delay)  # base_delay * factor ** (i - 1), grown step by step so a cap
     for attempt in range(1, attempts + 1):  # keeps large attempt counts from overflowing
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         raise ValueError("factor must be >= 1")
     delays = []
     raw = float(base_delay)  # base_delay * factor ** (i - 1), grown step by step so a cap
-    for attempt in range(1, attempts + 1):  # keeps large attempt counts from overflowing
+    for attempt in range(1, attempts + 2):  # keeps large attempt counts from overflowing
         try:
             value = await fn()
         except retry_on:
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
             else:
                 raw = raw * factor
             if jitter is not None:
-                delay = jitter(delay)
+                delay = None
             delays.append(delay)
             await sleep(delay)
         else:
```
