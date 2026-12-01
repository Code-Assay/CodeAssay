# task329 / tests: 2 surviving mutants

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 
 def assertion_density(source: str, min_asserts: int = 1) -> dict:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
         raise ValueError("min_asserts must be a non-negative int")
     tree = ast.parse(source)
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     if not isinstance(source, str):
         raise TypeError("source must be a str")
     if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
-        raise ValueError("min_asserts must be a non-negative int")
+        raise ValueError("XXmin_asserts must be a non-negative intXX")
     tree = ast.parse(source)
     per_test = {name: _count(node.body) for name, node in _tests(tree)}
     mean = round(sum(per_test.values()) / len(per_test), 2) if per_test else 0.0
```
