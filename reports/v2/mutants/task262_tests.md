# task262 / tests: 4 surviving mutants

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
