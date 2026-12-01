# task262 / tests_hidden: 7 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 class Channel:
     def __init__(self, capacity):
-        if isinstance(capacity, bool) or not isinstance(capacity, int):
+        if isinstance(capacity, bool) and not isinstance(capacity, int):
             raise TypeError("capacity must be an int")
         if capacity < 1:
             raise ValueError("capacity must be >= 1")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 class Channel:
     def __init__(self, capacity):
         if isinstance(capacity, bool) or not isinstance(capacity, int):
-            raise TypeError("capacity must be an int")
+            raise TypeError("XXcapacity must be an intXX")
         if capacity < 1:
             raise ValueError("capacity must be >= 1")
         self._capacity = capacity
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         if isinstance(capacity, bool) or not isinstance(capacity, int):
             raise TypeError("capacity must be an int")
         if capacity < 1:
-            raise ValueError("capacity must be >= 1")
+            raise ValueError("XXcapacity must be >= 1XX")
         self._capacity = capacity
         self._items = collections.deque()
         self._senders, self._receivers = collections.deque(), collections.deque()
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         self._capacity = capacity
         self._items = collections.deque()
         self._senders, self._receivers = collections.deque(), collections.deque()
-        self._closed = False
+        self._closed = None
 
     @property
     def size(self):
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,6 @@
     def size(self):
         return len(self._items)
 
-    @property
     def capacity(self):
         return self._capacity
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
     async def send(self, item):
         while True:
             if self._closed:
-                raise ChannelClosed("channel is closed")
+                raise ChannelClosed("XXchannel is closedXX")
             if len(self._items) < self._capacity:
                 self._items.append(item)
                 self._wake(self._receivers)
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
                 self._wake(self._senders)
                 return item
             if self._closed:
-                raise ChannelClosed("channel is closed and drained")
+                raise ChannelClosed("XXchannel is closed and drainedXX")
             await self._wait(self._receivers)
 
     def close(self):
```
