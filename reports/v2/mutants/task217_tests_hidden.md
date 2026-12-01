# task217 / tests_hidden: 10 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
 
 def _bindings(node: ast.AST) -> list[tuple[int, str, str]]:
-    line = getattr(node, "lineno", 0)
+    line = getattr(node, "lineno", 1)
     if isinstance(node, ast.Assign):
         return [(ln, n, "assign") for t in node.targets for ln, n in _names(t)]
     if isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if isinstance(node, ast.Assign):
         return [(ln, n, "assign") for t in node.targets for ln, n in _names(t)]
     if isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
-        return [(ln, n, "assign") for ln, n in _names(node.target)]
+        return [(ln, n, "XXassignXX") for ln, n in _names(node.target)]
     if isinstance(node, ast.withitem) and node.optional_vars is not None:
         return [(ln, n, "assign") for ln, n in _names(node.optional_vars)]
     if isinstance(node, ast.ExceptHandler) and node.name:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         return [(ln, n, "assign") for t in node.targets for ln, n in _names(t)]
     if isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
         return [(ln, n, "assign") for ln, n in _names(node.target)]
-    if isinstance(node, ast.withitem) and node.optional_vars is not None:
+    if isinstance(node, ast.withitem) and node.optional_vars is  None:
         return [(ln, n, "assign") for ln, n in _names(node.optional_vars)]
     if isinstance(node, ast.ExceptHandler) and node.name:
         return [(line, node.name, "assign")]
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     if isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
         return [(ln, n, "assign") for ln, n in _names(node.target)]
     if isinstance(node, ast.withitem) and node.optional_vars is not None:
-        return [(ln, n, "assign") for ln, n in _names(node.optional_vars)]
+        return [(ln, n, "XXassignXX") for ln, n in _names(node.optional_vars)]
     if isinstance(node, ast.ExceptHandler) and node.name:
         return [(line, node.name, "assign")]
     if isinstance(node, ast.arg):
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if isinstance(node, ast.withitem) and node.optional_vars is not None:
         return [(ln, n, "assign") for ln, n in _names(node.optional_vars)]
     if isinstance(node, ast.ExceptHandler) and node.name:
-        return [(line, node.name, "assign")]
+        return [(line, node.name, "XXassignXX")]
     if isinstance(node, ast.arg):
         return [(line, node.arg, "param")]
     if isinstance(node, _FUNCS):
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     if isinstance(node, _FUNCS):
         return [(line, node.name, "def")]
     if isinstance(node, ast.ClassDef):
-        return [(line, node.name, "class")]
+        return [(line, node.name, "XXclassXX")]
     if isinstance(node, (ast.Import, ast.ImportFrom)):
         out = []
         for alias in node.names:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     if isinstance(node, (ast.Import, ast.ImportFrom)):
         out = []
         for alias in node.names:
-            if alias.name != "*":
+            if alias.name != "XX*XX":
                 alias_line = getattr(alias, "lineno", line)
                 out.append((alias_line, alias.asname or alias.name.split(".")[0], "import"))
         return out
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         out = []
         for alias in node.names:
             if alias.name != "*":
-                alias_line = getattr(alias, "lineno", line)
+                alias_line = getattr(alias, "XXlinenoXX", line)
                 out.append((alias_line, alias.asname or alias.name.split(".")[0], "import"))
         return out
     if isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         entry
         for node in ast.walk(tree)
         for entry in _bindings(node)
-        if entry[1] in _BUILTINS and not entry[1].startswith("_")
+        if entry[1] in _BUILTINS and not entry[2].startswith("_")
     ]
     return sorted(found)
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         entry
         for node in ast.walk(tree)
         for entry in _bindings(node)
-        if entry[1] in _BUILTINS and not entry[1].startswith("_")
+        if entry[1] in _BUILTINS and not entry[1].startswith("XX_XX")
     ]
     return sorted(found)
```
