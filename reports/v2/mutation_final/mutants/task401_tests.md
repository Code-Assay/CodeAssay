# task401 / tests: 9 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _digest(path: str, limit=None) -> str:
     h = hashlib.sha256()
     with open(path, "rb") as fh:
-        if limit is None:
+        if limit is not None:
             for chunk in iter(lambda: fh.read(65536), b""):
                 h.update(chunk)
         else:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     h = hashlib.sha256()
     with open(path, "rb") as fh:
         if limit is None:
-            for chunk in iter(lambda: fh.read(65536), b""):
+            for chunk in iter(lambda: fh.read(65537), b""):
                 h.update(chunk)
         else:
             h.update(fh.read(limit))
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
     if not os.path.isdir(root):
         raise FileNotFoundError(root)
     if isinstance(min_size, bool) or not isinstance(min_size, int) or min_size < 0:
-        raise ValueError("min_size must be a non-negative int")
+        raise ValueError("XXmin_size must be a non-negative intXX")
     groups = []
     for by_size in _group(_files(root, min_size), lambda item: item[2]):
         for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     if isinstance(min_size, bool) or not isinstance(min_size, int) or min_size < 0:
         raise ValueError("min_size must be a non-negative int")
     groups = []
-    for by_size in _group(_files(root, min_size), lambda item: item[2]):
+    for by_size in _group(_files(root, min_size), lambda item: None):
         for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
             for by_full in _group(by_head, lambda item: _digest(item[1])):
                 groups.append(sorted(item[0] for item in by_full))
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         raise ValueError("min_size must be a non-negative int")
     groups = []
     for by_size in _group(_files(root, min_size), lambda item: item[2]):
-        for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
+        for by_head in _group(by_size, lambda item: _digest(item[1], 4097)):
             for by_full in _group(by_head, lambda item: _digest(item[1])):
                 groups.append(sorted(item[0] for item in by_full))
     return sorted(groups, key=lambda g: g[0])
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         raise ValueError("min_size must be a non-negative int")
     groups = []
     for by_size in _group(_files(root, min_size), lambda item: item[2]):
-        for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
+        for by_head in _group(by_size, lambda item: None):
             for by_full in _group(by_head, lambda item: _digest(item[1])):
                 groups.append(sorted(item[0] for item in by_full))
     return sorted(groups, key=lambda g: g[0])
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 
 def dedupe(root: str, action: str = "report", min_size: int = 1) -> int:
     if action not in ("report", "hardlink"):
-        raise ValueError(f"unknown action {action!r}")
+        raise ValueError(f"XXunknown action {action!r}XX")
     reclaimed = 0
     for group in find_duplicates(root, min_size):
         keep = os.path.join(root, *group[0].split("/"))
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         raise ValueError(f"unknown action {action!r}")
     reclaimed = 0
     for group in find_duplicates(root, min_size):
-        keep = os.path.join(root, *group[0].split("/"))
+        keep = os.path.join(root, *group[0].split("XX/XX"))
         for rel in group[1:]:
             path = os.path.join(root, *rel.split("/"))
             reclaimed += os.path.getsize(path)
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
     for group in find_duplicates(root, min_size):
         keep = os.path.join(root, *group[0].split("/"))
         for rel in group[1:]:
-            path = os.path.join(root, *rel.split("/"))
+            path = os.path.join(root, *rel.split("XX/XX"))
             reclaimed += os.path.getsize(path)
             if action == "hardlink":
                 os.remove(path)
```
