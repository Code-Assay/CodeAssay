# task401 / tests_hidden: 20 surviving mutants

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

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 
 def _files(root: str, min_size: int) -> list:
     found = []
-    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
+    for dirpath, dirnames, filenames in os.walk(root, followlinks=True):
         for name in filenames:
             full = os.path.join(dirpath, name)
             if os.path.islink(full) or not os.path.isfile(full):
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     return [group for group in buckets.values() if len(group) > 1]
 
 
-def find_duplicates(root: str, min_size: int = 1) -> list:
+def find_duplicates(root: str, min_size: int = 2) -> list:
     if not os.path.isdir(root):
         raise FileNotFoundError(root)
     if isinstance(min_size, bool) or not isinstance(min_size, int) or min_size < 0:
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

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     groups = []
     for by_size in _group(_files(root, min_size), lambda item: item[2]):
         for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
-            for by_full in _group(by_head, lambda item: _digest(item[1])):
+            for by_full in _group(by_head, lambda item: None):
                 groups.append(sorted(item[0] for item in by_full))
     return sorted(groups, key=lambda g: g[0])
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
             for by_full in _group(by_head, lambda item: _digest(item[1])):
                 groups.append(sorted(item[0] for item in by_full))
-    return sorted(groups, key=lambda g: g[0])
+    return sorted(groups, key=lambda g: g[1])
 
 
 def dedupe(root: str, action: str = "report", min_size: int = 1) -> int:
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
     return sorted(groups, key=lambda g: g[0])
 
 
-def dedupe(root: str, action: str = "report", min_size: int = 1) -> int:
+def dedupe(root: str, action: str = "report", min_size: int = 2) -> int:
     if action not in ("report", "hardlink"):
         raise ValueError(f"unknown action {action!r}")
     reclaimed = 0
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
 
 
 def dedupe(root: str, action: str = "report", min_size: int = 1) -> int:
-    if action not in ("report", "hardlink"):
+    if action not in ("report", "XXhardlinkXX"):
         raise ValueError(f"unknown action {action!r}")
     reclaimed = 0
     for group in find_duplicates(root, min_size):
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

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         raise ValueError(f"unknown action {action!r}")
     reclaimed = 0
     for group in find_duplicates(root, min_size):
-        keep = os.path.join(root, *group[0].split("/"))
+        keep = os.path.join(root, *group[1].split("/"))
         for rel in group[1:]:
             path = os.path.join(root, *rel.split("/"))
             reclaimed += os.path.getsize(path)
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

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         raise ValueError(f"unknown action {action!r}")
     reclaimed = 0
     for group in find_duplicates(root, min_size):
-        keep = os.path.join(root, *group[0].split("/"))
+        keep = None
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

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
         keep = os.path.join(root, *group[0].split("/"))
         for rel in group[1:]:
             path = os.path.join(root, *rel.split("/"))
-            reclaimed += os.path.getsize(path)
+            reclaimed = os.path.getsize(path)
             if action == "hardlink":
                 os.remove(path)
                 os.link(keep, path)
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         for rel in group[1:]:
             path = os.path.join(root, *rel.split("/"))
             reclaimed += os.path.getsize(path)
-            if action == "hardlink":
+            if action != "hardlink":
                 os.remove(path)
                 os.link(keep, path)
     return reclaimed
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         for rel in group[1:]:
             path = os.path.join(root, *rel.split("/"))
             reclaimed += os.path.getsize(path)
-            if action == "hardlink":
+            if action == "XXhardlinkXX":
                 os.remove(path)
                 os.link(keep, path)
     return reclaimed
```
