# task269 / tests_hidden: 9 surviving mutants

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         for entry in entries:
             if entry.name.startswith(".") and not show_hidden:
                 continue
-            (dirs if entry.is_dir(follow_symlinks=False) else files).append(entry)
+            (dirs if entry.is_dir(follow_symlinks=True) else files).append(entry)
     key = lambda e: (e.name.lower(), e.name)
     return sorted(dirs, key=key) + sorted(files, key=key)
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
 def _label(entry) -> str:
     if entry.is_symlink():
         return f"{entry.name} -> {os.readlink(entry.path)}"
-    if entry.is_dir(follow_symlinks=False):
+    if entry.is_dir(follow_symlinks=True):
         return entry.name + "/"
     return entry.name
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
 
 def _check(root, max_depth):
-    if max_depth is not None and max_depth < 0:
+    if max_depth is not None and max_depth <= 0:
         raise ValueError("max_depth must not be negative")
     if not os.path.exists(root):
         raise FileNotFoundError(root)
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
 
 def _check(root, max_depth):
-    if max_depth is not None and max_depth < 0:
+    if max_depth is not None and max_depth < 1:
         raise ValueError("max_depth must not be negative")
     if not os.path.exists(root):
         raise FileNotFoundError(root)
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 
 def _check(root, max_depth):
     if max_depth is not None and max_depth < 0:
-        raise ValueError("max_depth must not be negative")
+        raise ValueError("XXmax_depth must not be negativeXX")
     if not os.path.exists(root):
         raise FileNotFoundError(root)
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 def render_tree(root: str, max_depth: int | None = None, show_hidden: bool = False) -> str:
     _check(root, max_depth)
     lines = [os.path.basename(os.path.normpath(root))]
-    _walk(root, 0, max_depth, show_hidden, "", lines, [0, 0])
+    _walk(root, 0, max_depth, show_hidden, "", lines, [1, 0])
     return "\n".join(lines)
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 def render_tree(root: str, max_depth: int | None = None, show_hidden: bool = False) -> str:
     _check(root, max_depth)
     lines = [os.path.basename(os.path.normpath(root))]
-    _walk(root, 0, max_depth, show_hidden, "", lines, [0, 0])
+    _walk(root, 0, max_depth, show_hidden, "", lines, [0, 1])
     return "\n".join(lines)
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,6 +56,6 @@
 def count_entries(root: str, max_depth: int | None = None, show_hidden: bool = False) -> tuple[int, int]:
     _check(root, max_depth)
     counts = [0, 0]
-    _walk(root, 0, max_depth, show_hidden, "", [], counts)
+    _walk(root, 1, max_depth, show_hidden, "", [], counts)
     return counts[0], counts[1]
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,6 +56,6 @@
 def count_entries(root: str, max_depth: int | None = None, show_hidden: bool = False) -> tuple[int, int]:
     _check(root, max_depth)
     counts = [0, 0]
-    _walk(root, 0, max_depth, show_hidden, "", [], counts)
+    _walk(root, 0, max_depth, show_hidden, "XXXX", [], counts)
     return counts[0], counts[1]
```
