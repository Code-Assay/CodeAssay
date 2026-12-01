# task337 / tests_hidden: 16 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import ast
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
-_RANDOM = {"random", "randint", "choice", "shuffle"}
+_RANDOM = {"XXrandomXX", "randint", "choice", "shuffle"}
 _CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "utcnow"), ("date", "today")}
 _NETWORK = {("requests", "get"), ("socket", "create_connection")}
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import ast
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
-_RANDOM = {"random", "randint", "choice", "shuffle"}
+_RANDOM = {"random", "XXrandintXX", "choice", "shuffle"}
 _CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "utcnow"), ("date", "today")}
 _NETWORK = {("requests", "get"), ("socket", "create_connection")}
```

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

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         return None
     if len(chain) == 2:
         base, attr = chain
-        if attr == "sleep" and base in ("time", "asyncio"):
+        if attr == "sleep" and base in ("time", "XXasyncioXX"):
             return "sleep"
         if base == "random" and attr in _RANDOM and not seeded:
             return "random"
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         base, attr = chain
         if attr == "sleep" and base in ("time", "asyncio"):
             return "sleep"
-        if base == "random" and attr in _RANDOM and not seeded:
+        if base == "XXrandomXX" and attr in _RANDOM and not seeded:
             return "random"
         if (base, attr) in _CLOCK:
             return "clock"
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         if attr == "sleep" and base in ("time", "asyncio"):
             return "sleep"
         if base == "random" and attr in _RANDOM and not seeded:
-            return "random"
+            return "XXrandomXX"
         if (base, attr) in _CLOCK:
             return "clock"
         if (base, attr) in _NETWORK:
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
             yield node.name, node
         elif isinstance(node, ast.ClassDef):
             for item in node.body:
-                if isinstance(item, _FUNCS) and item.name.startswith("test_"):
+                if isinstance(item, _FUNCS) and item.name.startswith("XXtest_XX"):
                     yield f"{node.name}.{item.name}", item
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
             yield node.name, node
         elif isinstance(node, ast.ClassDef):
             for item in node.body:
-                if isinstance(item, _FUNCS) and item.name.startswith("test_"):
+                if isinstance(item, _FUNCS) or item.name.startswith("test_"):
                     yield f"{node.name}.{item.name}", item
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
         elif isinstance(node, ast.ClassDef):
             for item in node.body:
                 if isinstance(item, _FUNCS) and item.name.startswith("test_"):
-                    yield f"{node.name}.{item.name}", item
+                    yield f"XX{node.name}.{item.name}XX", item
 
 
 def flaky_signals(source: str) -> list:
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

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -66,7 +66,7 @@
         seed_lines = [n.lineno for n in nodes if isinstance(n, ast.Call) and _attr_chain(n.func) == ("random", "seed")]
         for node in nodes:
             if isinstance(node, ast.Call):
-                seeded = any(line < node.lineno for line in seed_lines)
+                seeded = any(line <= node.lineno for line in seed_lines)
                 signal = _signal(node, seeded)
                 if signal:
                     found.append((node.lineno, name, signal))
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
