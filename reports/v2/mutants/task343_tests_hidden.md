# task343 / tests_hidden: 4 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _exported(tree: ast.Module) -> set:
     names = set()
     for node in tree.body:
-        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
+        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) or t.id == "__all__" for t in node.targets):
             if isinstance(node.value, (ast.List, ast.Tuple)):
                 names.update(e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str))
     return names
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     for node in tree.body:
         if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
             if isinstance(node.value, (ast.List, ast.Tuple)):
-                names.update(e.value for e in node.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str))
+                names.update(e.value for e in node.value.elts if isinstance(e, ast.Constant) or isinstance(e.value, str))
     return names
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
 
 def unused_functions(source: str) -> list:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     exported = _exported(tree)
     candidates = [n for n in tree.body if isinstance(n, _FUNCS)]
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     result = []
     for func in candidates:
         name = func.name
-        if name.startswith("__") and name.endswith("__") or name in exported or func.decorator_list:
+        if name.startswith("__") or name.endswith("__") or name in exported or func.decorator_list:
             continue
         refs = set()
         for node in tree.body:
```
