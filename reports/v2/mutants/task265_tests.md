# task265 / tests: 15 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 class AsyncPool:
     def __init__(self, factory, max_size):
         if isinstance(max_size, bool) or not isinstance(max_size, int):
-            raise TypeError("max_size must be an int")
+            raise TypeError("XXmax_size must be an intXX")
         if max_size < 1:
             raise ValueError("max_size must be >= 1")
         self._factory = factory
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         if isinstance(max_size, bool) or not isinstance(max_size, int):
             raise TypeError("max_size must be an int")
         if max_size < 1:
-            raise ValueError("max_size must be >= 1")
+            raise ValueError("XXmax_size must be >= 1XX")
         self._factory = factory
         self._max_size = max_size
         self._idle = []
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         if max_size < 1:
             raise ValueError("max_size must be >= 1")
         self._factory = factory
-        self._max_size = max_size
+        self._max_size = None
         self._idle = []
         self._in_use = []
         self._closed = False
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         self._max_size = max_size
         self._idle = []
         self._in_use = []
-        self._closed = False
+        self._closed = None
         self._waiting = 0
         self._permits = asyncio.Semaphore(max_size)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         self._idle = []
         self._in_use = []
         self._closed = False
-        self._waiting = 0
+        self._waiting = 1
         self._permits = asyncio.Semaphore(max_size)
 
     @property
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
 
     async def acquire(self, timeout=None):
         if self._closed:
-            raise RuntimeError("pool is closed")
+            raise RuntimeError("XXpool is closedXX")
         if timeout is not None and timeout < 0:
             raise ValueError("timeout must be >= 0")
         self._waiting += 1
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if self._closed:
             raise RuntimeError("pool is closed")
         if timeout is not None and timeout < 0:
-            raise ValueError("timeout must be >= 0")
+            raise ValueError("XXtimeout must be >= 0XX")
         self._waiting += 1
         try:
             if timeout is None or not self._permits.locked():
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             raise RuntimeError("pool is closed")
         if timeout is not None and timeout < 0:
             raise ValueError("timeout must be >= 0")
-        self._waiting += 1
+        self._waiting = 1
         try:
             if timeout is None or not self._permits.locked():
                 await self._permits.acquire()
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             raise RuntimeError("pool is closed")
         if timeout is not None and timeout < 0:
             raise ValueError("timeout must be >= 0")
-        self._waiting += 1
+        self._waiting += 2
         try:
             if timeout is None or not self._permits.locked():
                 await self._permits.acquire()
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
                 try:
                     await asyncio.wait_for(self._permits.acquire(), timeout)
                 except asyncio.TimeoutError:
-                    raise TimeoutError("no resource available within %s seconds" % timeout)
+                    raise TimeoutError("XXno resource available within %s secondsXX" % timeout)
         finally:
             self._waiting -= 1
         if self._closed:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
                 except asyncio.TimeoutError:
                     raise TimeoutError("no resource available within %s seconds" % timeout)
         finally:
-            self._waiting -= 1
+            self._waiting = 1
         if self._closed:
             self._permits.release()
             raise RuntimeError("pool is closed")
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
                 except asyncio.TimeoutError:
                     raise TimeoutError("no resource available within %s seconds" % timeout)
         finally:
-            self._waiting -= 1
+            self._waiting += 1
         if self._closed:
             self._permits.release()
             raise RuntimeError("pool is closed")
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
             self._waiting -= 1
         if self._closed:
             self._permits.release()
-            raise RuntimeError("pool is closed")
+            raise RuntimeError("XXpool is closedXX")
         try:
             resource = self._idle.pop() if self._idle else await self._factory()
         except BaseException:
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
             if close is not None:
                 await close()
             self._permits.release()
-            raise RuntimeError("pool is closed")
+            raise RuntimeError("XXpool is closedXX")
         self._in_use.append(resource)
         return resource
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
                 self._idle.append(resource)
                 self._permits.release()
                 return
-        raise ValueError("resource is not in use")
+        raise ValueError("XXresource is not in useXX")
 
     @contextlib.asynccontextmanager
     async def lease(self, timeout=None):
```
