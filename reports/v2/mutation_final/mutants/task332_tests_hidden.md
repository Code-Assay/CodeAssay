# task332 / tests_hidden: 10 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     lines = docstring.splitlines()
     names: list = []
     for index, line in enumerate(lines):
-        if line.strip() in ("Args:", "Arguments:"):
+        if line.strip() in ("Args:", "XXArguments:XX"):
             base = len(line) - len(line.lstrip())
             for entry in lines[index + 1:]:
                 if not entry.strip() or len(entry) - len(entry.lstrip()) <= base:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         if line.strip() in ("Args:", "Arguments:"):
             base = len(line) - len(line.lstrip())
             for entry in lines[index + 1:]:
-                if not entry.strip() or len(entry) - len(entry.lstrip()) <= base:
+                if not entry.strip() or len(entry) + len(entry.lstrip()) <= base:
                     break
                 m = _ENTRY.match(entry.strip())
                 if m:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         if line.strip() in ("Args:", "Arguments:"):
             base = len(line) - len(line.lstrip())
             for entry in lines[index + 1:]:
-                if not entry.strip() or len(entry) - len(entry.lstrip()) <= base:
+                if not entry.strip() or len(entry) - len(entry.lstrip()) < base:
                     break
                 m = _ENTRY.match(entry.strip())
                 if m:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         if line.strip() in ("Args:", "Arguments:"):
             base = len(line) - len(line.lstrip())
             for entry in lines[index + 1:]:
-                if not entry.strip() or len(entry) - len(entry.lstrip()) <= base:
+                if not entry.strip() and len(entry) - len(entry.lstrip()) <= base:
                     break
                 m = _ENTRY.match(entry.strip())
                 if m:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 def _signature(func, is_method: bool) -> list:
     a = func.args
     names = [p.arg for p in a.posonlyargs + a.args]
-    if is_method and names and names[0] in ("self", "cls"):
+    if is_method and names and names[0] in ("self", "XXclsXX"):
         names = names[1:]
     if a.vararg:
         names.append(a.vararg.arg)
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     names += [p.arg for p in a.kwonlyargs]
     if a.kwarg:
         names.append(a.kwarg.arg)
-    return [n for n in names if not n.startswith("_")]
+    return [n for n in names if not n.startswith("XX_XX")]
 
 
 def docstring_arg_issues(source: str) -> list:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 
 def docstring_arg_issues(source: str) -> list:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     issues: list = []
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
             if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                 name = prefix + node.name
                 doc = ast.get_docstring(node, clean=False)
-                if doc is not None and any(l.strip() in ("Args:", "Arguments:") for l in doc.splitlines()):
+                if doc is not None and any(l.strip() in ("Args:", "XXArguments:XX") for l in doc.splitlines()):
                     documented = _documented(doc)
                     params = _signature(node, in_class)
                     for d in documented:
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
                             issues.append(f"line {node.lineno}: {name} is missing documentation for {p}")
                 visit(node.body, name + ".", False)
             elif isinstance(node, ast.ClassDef):
-                visit(node.body, prefix + node.name + ".", True)
+                visit(node.body, prefix + node.name + "XX.XX", True)
             else:
                 for child in ast.iter_child_nodes(node):
                     if isinstance(child, ast.stmt):
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
                 for child in ast.iter_child_nodes(node):
                     if isinstance(child, ast.stmt):
                         visit([child], prefix, in_class)
-                    elif isinstance(getattr(child, "body", None), list):
+                    elif isinstance(getattr(child, "XXbodyXX", None), list):
                         visit(child.body, prefix, in_class)
 
     visit(tree.body, "", False)
```
