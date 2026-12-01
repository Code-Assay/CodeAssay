# task396 / tests: 7 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 class BatchWriter:
     def __init__(self, flush, batch_size: int, flush_interval: float, clock):
         if not callable(flush):
-            raise TypeError("flush must be callable")
+            raise TypeError("XXflush must be callableXX")
         if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
             raise ValueError("batch_size must be an int >= 1")
         if (isinstance(flush_interval, bool) or not isinstance(flush_interval, (int, float))
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         if not callable(flush):
             raise TypeError("flush must be callable")
         if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
-            raise ValueError("batch_size must be an int >= 1")
+            raise ValueError("XXbatch_size must be an int >= 1XX")
         if (isinstance(flush_interval, bool) or not isinstance(flush_interval, (int, float))
                 or not math.isfinite(flush_interval) or flush_interval <= 0):
             raise ValueError("flush_interval must be a positive number")
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
             raise ValueError("batch_size must be an int >= 1")
         if (isinstance(flush_interval, bool) or not isinstance(flush_interval, (int, float))
                 or not math.isfinite(flush_interval) or flush_interval <= 0):
-            raise ValueError("flush_interval must be a positive number")
+            raise ValueError("XXflush_interval must be a positive numberXX")
         self._flush = flush
         self._batch_size = batch_size
         self._interval = flush_interval
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         self._interval = flush_interval
         self._clock = clock
         self._batch = []
-        self._first_at = None
+        self._first_at = ""
         self._lock = asyncio.Lock()
         self._closed = False
         self._flushed = 0
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         self._batch = []
         self._first_at = None
         self._lock = asyncio.Lock()
-        self._closed = False
+        self._closed = None
         self._flushed = 0
 
     @property
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
             return False
         items = self._batch
         self._batch = []
-        self._first_at = None
+        self._first_at = ""
         async with self._lock:
             await self._flush(items)
             self._flushed += 1
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
 
     async def add(self, item) -> None:
         if self._closed:
-            raise RuntimeError("writer is closed")
+            raise RuntimeError("XXwriter is closedXX")
         if not self._batch:
             self._first_at = self._clock()
         self._batch.append(item)
```
