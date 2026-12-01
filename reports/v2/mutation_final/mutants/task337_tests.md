# task337 / tests: 7 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import ast
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
-_RANDOM = {"random", "randint", "choice", "shuffle"}
+_RANDOM = {"random", "randint", "XXchoiceXX", "shuffle"}
 _CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "utcnow"), ("date", "today")}
 _NETWORK = {("requests", "get"), ("socket", "create_connection")}
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import ast
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
-_RANDOM = {"random", "randint", "choice", "shuffle"}
+_RANDOM = {"random", "randint", "choice", "XXshuffleXX"}
 _CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "utcnow"), ("date", "today")}
 _NETWORK = {("requests", "get"), ("socket", "create_connection")}
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
 _RANDOM = {"random", "randint", "choice", "shuffle"}
-_CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "utcnow"), ("date", "today")}
+_CLOCK = {("time", "time"), ("datetime", "now"), ("XXdatetimeXX", "utcnow"), ("date", "today")}
 _NETWORK = {("requests", "get"), ("socket", "create_connection")}
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
 _RANDOM = {"random", "randint", "choice", "shuffle"}
-_CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "utcnow"), ("date", "today")}
+_CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "XXutcnowXX"), ("date", "today")}
 _NETWORK = {("requests", "get"), ("socket", "create_connection")}
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
 def _signal(call: ast.Call, seeded: bool):
     chain = _attr_chain(call.func)
-    if not chain or len(chain) < 2:
+    if not chain and len(chain) < 2:
         return None
     if len(chain) == 2:
         base, attr = chain
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
 
 def flaky_signals(source: str) -> list:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     found = []
     for name, func in _tests(tree):
```

## mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -74,5 +74,5 @@
                 it = node.iter
                 if isinstance(it, ast.Set) or (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "set"):
                     found.append((node.lineno, name, "order"))
-    return sorted(found, key=lambda item: (item[0], item[2], item[1]))
+    return sorted(found, key=lambda item: (item[0], item[2], item[2]))
```
