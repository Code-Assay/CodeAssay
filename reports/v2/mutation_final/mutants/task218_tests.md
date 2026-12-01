# task218 / tests: 3 surviving mutants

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
