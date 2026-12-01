# task392 / tests_hidden: 7 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 ) -> list:
     if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
             or not math.isfinite(timeout) or timeout <= 0):
-        raise ValueError("timeout must be a finite positive number")
+        raise ValueError("XXtimeout must be a finite positive numberXX")
     if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0):
         raise ValueError("limit must be None or a positive int")
     sources = list(sources)
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
             or not math.isfinite(timeout) or timeout <= 0):
         raise ValueError("timeout must be a finite positive number")
-    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0):
+    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit < 0):
         raise ValueError("limit must be None or a positive int")
     sources = list(sources)
     for source in sources:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
             or not math.isfinite(timeout) or timeout <= 0):
         raise ValueError("timeout must be a finite positive number")
-    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0):
+    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 1):
         raise ValueError("limit must be None or a positive int")
     sources = list(sources)
     for source in sources:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
             or not math.isfinite(timeout) or timeout <= 0):
         raise ValueError("timeout must be a finite positive number")
-    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0):
+    if limit is not None and (isinstance(limit, bool) and not isinstance(limit, int) or limit <= 0):
         raise ValueError("limit must be None or a positive int")
     sources = list(sources)
     for source in sources:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             or not math.isfinite(timeout) or timeout <= 0):
         raise ValueError("timeout must be a finite positive number")
     if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0):
-        raise ValueError("limit must be None or a positive int")
+        raise ValueError("XXlimit must be None or a positive intXX")
     sources = list(sources)
     for source in sources:
         if not hasattr(source, "__aiter__"):
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     sources = list(sources)
     for source in sources:
         if not hasattr(source, "__aiter__"):
-            raise TypeError("every source must be an async iterable")
+            raise TypeError("XXevery source must be an async iterableXX")
     results: list = []
     tasks: list[asyncio.Task] = []
     errors: list[BaseException] = []
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     errors: list[BaseException] = []
 
     def cancel_others() -> None:
-        current = asyncio.current_task()
+        current = None
         for task in tasks:
             if task is not current:
                 task.cancel()
```
