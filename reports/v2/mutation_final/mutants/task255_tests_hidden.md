# task255 / tests_hidden: 6 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 
 def _close(aw):
-    if hasattr(aw, "close"):
+    if hasattr(aw, "XXcloseXX"):
         aw.close()
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 async def gather_limited(coros, limit, cancel_on_error=True):
     if limit < 1:
-        raise ValueError("limit must be >= 1")
+        raise ValueError("XXlimit must be >= 1XX")
     coros = list(coros)
     if not coros:
         return []
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     if not coros:
         return []
     sem = asyncio.Semaphore(limit)
-    failed = False
+    failed = None
 
     async def run(aw):
         nonlocal failed
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         try:
             async with sem:
                 if failed:
-                    _close(aw)
+                    _close(None)
                     return None
                 return await aw
         except asyncio.CancelledError:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
                     return None
                 return await aw
         except asyncio.CancelledError:
-            _close(aw)
+            _close(None)
             raise
         except Exception:
             if cancel_on_error:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,6 +41,6 @@
     except BaseException:
         for task in tasks:
             task.cancel()
-        await asyncio.gather(*tasks, return_exceptions=True)
+        await asyncio.gather(*tasks, return_exceptions=False)
         raise
```
