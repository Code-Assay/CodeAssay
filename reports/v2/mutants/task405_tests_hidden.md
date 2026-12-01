# task405 / tests_hidden: 8 surviving mutants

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

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             if os.path.islink(full) or not os.path.isfile(full):
                 continue
             st = os.stat(full)
-            rel = os.path.relpath(full, root).replace(os.sep, "/")
+            rel = os.path.relpath(full, root).replace(os.sep, "XX/XX")
             snap[rel] = (st.st_size, st.st_mtime_ns)
     return snap
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     for path in new.keys() - state.keys():
         events.append(("created", path))
     for path in state.keys() - new.keys():
-        events.append(("deleted", path))
+        events.append(("XXdeletedXX", path))
     for path in new.keys() & state.keys():
         if new[path] != state[path]:
             events.append(("modified", path))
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

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     for path in new.keys() & state.keys():
         if new[path] != state[path]:
             events.append(("modified", path))
-    events.sort(key=lambda e: (e[1], e[0]))
+    events.sort(key=lambda e: None)
     return new, events
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 
 
 def run_watch(root: str, iterations: int, sleep, on_event) -> int:
-    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 0:
+    if isinstance(iterations, bool) and not isinstance(iterations, int) or iterations < 0:
         raise ValueError("iterations must be a non-negative int")
     state = _snapshot(root)
     total = 0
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
