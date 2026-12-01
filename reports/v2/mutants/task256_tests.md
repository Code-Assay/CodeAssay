# task256 / tests: 5 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def throttle(seconds, clock):
     if seconds < 0:
-        raise ValueError("seconds must be >= 0")
+        raise ValueError("XXseconds must be >= 0XX")
 
     def decorator(fn):
         lock = threading.Lock()
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
     def decorator(fn):
         lock = threading.Lock()
-        state = {"last": None, "result": None}
+        state = {"last": None, "XXresultXX": None}
 
         @functools.wraps(fn)
         def wrapper(*args, **kwargs):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,6 @@
         lock = threading.Lock()
         state = {"last": None, "result": None}
 
-        @functools.wraps(fn)
         def wrapper(*args, **kwargs):
             with lock:
                 now = clock()
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 
 def debounce(seconds, clock):
     if seconds < 0:
-        raise ValueError("seconds must be >= 0")
+        raise ValueError("XXseconds must be >= 0XX")
 
     def decorator(fn):
         lock = threading.Lock()
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,6 @@
         lock = threading.Lock()
         state = {"pending": None}
 
-        @functools.wraps(fn)
         def wrapper(*args, **kwargs):
             with lock:
                 state["pending"] = (args, kwargs, clock())
```
