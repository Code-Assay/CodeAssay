# task405 / tests: 4 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     if not os.path.isdir(root):
         raise FileNotFoundError(root)
     snap = {}
-    for dirpath, _, filenames in os.walk(root, followlinks=False):
+    for dirpath, _, filenames in os.walk(root, followlinks=True):
         for name in filenames:
             full = os.path.join(dirpath, name)
             if os.path.islink(full) or not os.path.isfile(full):
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         for name in filenames:
             full = os.path.join(dirpath, name)
             if os.path.islink(full) or not os.path.isfile(full):
-                continue
+                break
             st = os.stat(full)
             rel = os.path.relpath(full, root).replace(os.sep, "/")
             snap[rel] = (st.st_size, st.st_mtime_ns)
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     for path in new.keys() & state.keys():
         if new[path] != state[path]:
             events.append(("modified", path))
-    events.sort(key=lambda e: (e[1], e[0]))
+    events.sort(key=lambda e: (e[1], e[1]))
     return new, events
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
 
 def run_watch(root: str, iterations: int, sleep, on_event) -> int:
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 0:
-        raise ValueError("iterations must be a non-negative int")
+        raise ValueError("XXiterations must be a non-negative intXX")
     state = _snapshot(root)
     total = 0
     for _ in range(iterations):
```
