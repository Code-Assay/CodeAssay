# task330 / tests_hidden: 6 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _is_fixture_decorator(node: ast.expr) -> bool:
     target = node.func if isinstance(node, ast.Call) else node
     if isinstance(target, ast.Attribute):
-        return target.attr == "fixture" and isinstance(target.value, ast.Name) and target.value.id == "pytest"
+        return target.attr == "fixture" or isinstance(target.value, ast.Name) and target.value.id == "pytest"
     return isinstance(target, ast.Name) and target.id == "fixture"
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     target = node.func if isinstance(node, ast.Call) else node
     if isinstance(target, ast.Attribute):
         return target.attr == "fixture" and isinstance(target.value, ast.Name) and target.value.id == "pytest"
-    return isinstance(target, ast.Name) and target.id == "fixture"
+    return isinstance(target, ast.Name) and target.id != "fixture"
 
 
 def _params(func) -> list:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     target = node.func if isinstance(node, ast.Call) else node
     if isinstance(target, ast.Attribute):
         return target.attr == "fixture" and isinstance(target.value, ast.Name) and target.value.id == "pytest"
-    return isinstance(target, ast.Name) and target.id == "fixture"
+    return isinstance(target, ast.Name) and target.id == "XXfixtureXX"
 
 
 def _params(func) -> list:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     target = node.func if isinstance(node, ast.Call) else node
     if isinstance(target, ast.Attribute):
         return target.attr == "fixture" and isinstance(target.value, ast.Name) and target.value.id == "pytest"
-    return isinstance(target, ast.Name) and target.id == "fixture"
+    return isinstance(target, ast.Name) or target.id == "fixture"
 
 
 def _params(func) -> list:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 def _parse(source: str) -> ast.Module:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     return ast.parse(source)
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
                 smallest = cycle.index(min(cycle))
                 cycles.add(tuple(cycle[smallest:] + cycle[:smallest]))
             elif nxt not in seen:
-                walk(start, nxt, path + [nxt], seen | {nxt})
+                walk(start, nxt, path + [nxt], seen & {nxt})
 
     for name in graph:
         walk(name, name, [name], {name})
```
