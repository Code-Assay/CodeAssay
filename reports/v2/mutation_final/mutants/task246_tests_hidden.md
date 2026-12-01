# task246 / tests_hidden: 21 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 import re
 
-_UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
+_UNRESERVED = set("XXABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~XX")
 _RESERVED = set(":/?#[]@!$&'()*+,;=")
 _NAME = re.compile(r"^[A-Za-z0-9_]+$")
 _TRIPLET = re.compile(r"%[0-9A-Fa-f]{2}")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import re
 
 _UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
-_RESERVED = set(":/?#[]@!$&'()*+,;=")
+_RESERVED = set("XX:/?#[]@!$&'()*+,;=XX")
 _NAME = re.compile(r"^[A-Za-z0-9_]+$")
 _TRIPLET = re.compile(r"%[0-9A-Fa-f]{2}")
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
         if ch in _UNRESERVED or (keep_reserved and ch in _RESERVED):
             out.append(ch)
         else:
-            out.append("".join(f"%{b:02X}" for b in ch.encode("utf-8")))
+            out.append("XXXX".join(f"%{b:02X}" for b in ch.encode("utf-8")))
         i += 1
     return "".join(out)
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 
 
 def _expression(body: str, variables: dict) -> str:
-    if body == "":
+    if body == "XXXX":
         raise ValueError("empty expression")
     op = ""
     if body[0] in "+?":
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
 
 def _expression(body: str, variables: dict) -> str:
     if body == "":
-        raise ValueError("empty expression")
+        raise ValueError("XXempty expressionXX")
     op = ""
     if body[0] in "+?":
         op, body = body[0], body[1:]
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 def _expression(body: str, variables: dict) -> str:
     if body == "":
         raise ValueError("empty expression")
-    op = ""
+    op = "XXXX"
     if body[0] in "+?":
         op, body = body[0], body[1:]
     elif not body[0].isalnum() and body[0] != "_":
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 def _expression(body: str, variables: dict) -> str:
     if body == "":
         raise ValueError("empty expression")
-    op = ""
+    op = None
     if body[0] in "+?":
         op, body = body[0], body[1:]
     elif not body[0].isalnum() and body[0] != "_":
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     if body == "":
         raise ValueError("empty expression")
     op = ""
-    if body[0] in "+?":
+    if body[0] in "XX+?XX":
         op, body = body[0], body[1:]
     elif not body[0].isalnum() and body[0] != "_":
         raise ValueError(f"unsupported operator: {body[0]!r}")
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     op = ""
     if body[0] in "+?":
         op, body = body[0], body[1:]
-    elif not body[0].isalnum() and body[0] != "_":
+    elif not body[0].isalnum() and body[1] != "_":
         raise ValueError(f"unsupported operator: {body[0]!r}")
     names = body.split(",")
     for name in names:
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     op = ""
     if body[0] in "+?":
         op, body = body[0], body[1:]
-    elif not body[0].isalnum() and body[0] != "_":
+    elif not body[0].isalnum() and body[0] == "_":
         raise ValueError(f"unsupported operator: {body[0]!r}")
     names = body.split(",")
     for name in names:
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     op = ""
     if body[0] in "+?":
         op, body = body[0], body[1:]
-    elif not body[0].isalnum() and body[0] != "_":
+    elif not body[0].isalnum() and body[0] != "XX_XX":
         raise ValueError(f"unsupported operator: {body[0]!r}")
     names = body.split(",")
     for name in names:
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     if body[0] in "+?":
         op, body = body[0], body[1:]
     elif not body[0].isalnum() and body[0] != "_":
-        raise ValueError(f"unsupported operator: {body[0]!r}")
+        raise ValueError(f"unsupported operator: {body[1]!r}")
     names = body.split(",")
     for name in names:
         if not _NAME.fullmatch(name):
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     if body[0] in "+?":
         op, body = body[0], body[1:]
     elif not body[0].isalnum() and body[0] != "_":
-        raise ValueError(f"unsupported operator: {body[0]!r}")
+        raise ValueError(f"XXunsupported operator: {body[0]!r}XX")
     names = body.split(",")
     for name in names:
         if not _NAME.fullmatch(name):
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     names = body.split(",")
     for name in names:
         if not _NAME.fullmatch(name):
-            raise ValueError(f"invalid variable name: {name!r}")
+            raise ValueError(f"XXinvalid variable name: {name!r}XX")
     present = [(n, variables[n]) for n in names if variables.get(n) is not None]
     if op == "?":
         if not present:
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     if op == "?":
         if not present:
             return ""
-        return "?" + "&".join(f"{n}={_value(v, False)}" for n, v in present)
+        return "?" + "&".join(f"{n}={_value(v, True)}" for n, v in present)
     return ",".join(_value(v, op == "+") for _, v in present)
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
         if not present:
             return ""
         return "?" + "&".join(f"{n}={_value(v, False)}" for n, v in present)
-    return ",".join(_value(v, op == "+") for _, v in present)
+    return "XX,XX".join(_value(v, op == "+") for _, v in present)
 
 
 def expand(template: str, variables: dict) -> str:
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
 
 def expand(template: str, variables: dict) -> str:
     if not isinstance(template, str):
-        raise TypeError("template must be a str")
+        raise TypeError("XXtemplate must be a strXX")
     out = []
     i = 0
     while i < len(template):
```

## mutant 84
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         ch = template[i]
         if ch == "{":
             close = template.find("}", i)
-            if close < 0:
+            if close <= 0:
                 raise ValueError("unbalanced '{'")
             out.append(_expression(template[i + 1:close], variables))
             i = close + 1
```

## mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         ch = template[i]
         if ch == "{":
             close = template.find("}", i)
-            if close < 0:
+            if close < 1:
                 raise ValueError("unbalanced '{'")
             out.append(_expression(template[i + 1:close], variables))
             i = close + 1
```

## mutant 86
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         if ch == "{":
             close = template.find("}", i)
             if close < 0:
-                raise ValueError("unbalanced '{'")
+                raise ValueError("XXunbalanced '{'XX")
             out.append(_expression(template[i + 1:close], variables))
             i = close + 1
         elif ch == "}":
```

## mutant 94
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
             out.append(_expression(template[i + 1:close], variables))
             i = close + 1
         elif ch == "}":
-            raise ValueError("unbalanced '}'")
+            raise ValueError("XXunbalanced '}'XX")
         else:
             out.append(ch)
             i += 1
```
