# task267 / tests: 8 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _default_pid_alive(pid: int) -> bool:
     try:
-        os.kill(pid, 0)
+        os.kill(pid, 1)
     except ProcessLookupError:
         return False
     except PermissionError:
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 class FileLock:
     def __init__(self, path, stale_seconds, clock=time.time, pid_alive=None):
         if stale_seconds <= 0:
-            raise ValueError("stale_seconds must be positive")
+            raise ValueError("XXstale_seconds must be positiveXX")
         self.path = path
         self.stale_seconds = stale_seconds
         self.clock = clock
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         self.clock = clock
         self.pid_alive = pid_alive if pid_alive is not None else _default_pid_alive
         self.locked = False
-        self._content = None
+        self._content = ""
 
     def _try_create(self) -> bool:
         try:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     def _is_stale(self) -> bool:
         try:
             with open(self.path) as fh:
-                pid_text, time_text, rest = fh.read().split("\n", 2)
+                pid_text, time_text, rest = fh.read().split("\n", 3)
             if rest != "":
                 return True
             pid, stamp = int(pid_text), float(time_text)
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         if self.locked:
             return True
         deadline = self.clock() + timeout
-        cleared = False
+        cleared = None
         while True:
             if self._try_create():
                 self.locked = True
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
                 self.locked = True
                 return True
             if not cleared and self._is_stale():
-                cleared = True
+                cleared = False
                 with contextlib.suppress(FileNotFoundError):
                     os.remove(self.path)
                 continue
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
                 self.locked = True
                 return True
             if not cleared and self._is_stale():
-                cleared = True
+                cleared = None
                 with contextlib.suppress(FileNotFoundError):
                     os.remove(self.path)
                 continue
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
 
     def release(self) -> None:
         if not self.locked:
-            raise RuntimeError("lock is not held by this instance")
+            raise RuntimeError("XXlock is not held by this instanceXX")
         with contextlib.suppress(FileNotFoundError):
             with open(self.path) as fh:
                 current = fh.read()
```
