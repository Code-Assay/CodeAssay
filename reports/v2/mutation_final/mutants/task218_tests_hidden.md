# task218 / tests_hidden: 10 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 import ast
 import sys
 
-_ORDER = {"stdlib": 0, "third-party": 1, "local": 2}
+_ORDER = {"stdlib": 0, "third-party": 1, "local": 3}
 
 
 def _entries(tree: ast.Module) -> list[tuple[int, str]]:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         if isinstance(stmt, ast.Import):
             found.extend((stmt.lineno, alias.name) for alias in stmt.names)
         elif isinstance(stmt, ast.ImportFrom):
-            found.append((stmt.lineno, "." * stmt.level + (stmt.module or "")))
+            found.append((stmt.lineno, "XX.XX" * stmt.level + (stmt.module or "")))
         else:
             break
     return found
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         if isinstance(stmt, ast.Import):
             found.extend((stmt.lineno, alias.name) for alias in stmt.names)
         elif isinstance(stmt, ast.ImportFrom):
-            found.append((stmt.lineno, "." * stmt.level + (stmt.module or "")))
+            found.append((stmt.lineno, "." * stmt.level + (stmt.module or "XXXX")))
         else:
             break
     return found
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
 
 
 def _group(module: str, local_prefixes: tuple[str, ...]) -> str:
-    if module.startswith("."):
+    if module.startswith("XX.XX"):
         return "local"
     for prefix in local_prefixes:
         if module == prefix or module.startswith(prefix + "."):
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
 
 def _group(module: str, local_prefixes: tuple[str, ...]) -> str:
     if module.startswith("."):
-        return "local"
+        return "XXlocalXX"
     for prefix in local_prefixes:
         if module == prefix or module.startswith(prefix + "."):
             return "local"
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     for prefix in local_prefixes:
         if module == prefix or module.startswith(prefix + "."):
             return "local"
-    if module.split(".")[0] in sys.stdlib_module_names:
+    if module.split("XX.XX")[0] in sys.stdlib_module_names:
         return "stdlib"
     return "third-party"
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 def import_order_issues(source: str, local_prefixes: tuple[str, ...] = ("src",)) -> list[str]:
     tree = ast.parse(source)
     issues: list[str] = []
-    previous_group: str | None = None
+    previous_group: str & None = None
     last_in_group: dict[str, str] = {}
     seen_non_future = False
     for line, module in _entries(tree):
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     issues: list[str] = []
     previous_group: str | None = None
     last_in_group: dict[str, str] = {}
-    seen_non_future = False
+    seen_non_future = None
     for line, module in _entries(tree):
         if module == "__future__":
             if seen_non_future:
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         if module == "__future__":
             if seen_non_future:
                 issues.append(f"line {line}: __future__ import not first")
-            continue
+            break
         seen_non_future = True
         group = _group(module, local_prefixes)
         if previous_group is not None and _ORDER[group] < _ORDER[previous_group]:
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         if previous_group is not None and _ORDER[group] < _ORDER[previous_group]:
             issues.append(f"line {line}: {module} is {group} but follows a {previous_group} import")
         last = last_in_group.get(group)
-        if last is not None and module.lower() < last.lower():
+        if last is not None and module.lower() <= last.lower():
             issues.append(f"line {line}: {module} is not sorted")
         previous_group = group
         last_in_group[group] = module
```
