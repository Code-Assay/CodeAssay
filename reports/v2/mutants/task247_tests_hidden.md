# task247 / tests_hidden: 7 surviving mutants

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         elif ch == "<" and not quoted:
             angle = True
         elif ch == ">" and not quoted:
-            angle = False
+            angle = None
         if ch == sep and not quoted and not angle:
             parts.append("".join(buf))
             buf = []
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         else:
             buf.append(ch)
     if quoted:
-        raise ValueError("unbalanced double quote")
+        raise ValueError("XXunbalanced double quoteXX")
     parts.append("".join(buf))
     return parts
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
 def _parse_one(link: str) -> dict:
     link = link.strip()
-    if not link.startswith("<") or ">" not in link:
+    if not link.startswith("<") and ">" not in link:
         raise ValueError(f"link must be in angle brackets: {link!r}")
     close = link.index(">")
     result: dict = {"url": link[1:close]}
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 def _parse_one(link: str) -> dict:
     link = link.strip()
     if not link.startswith("<") or ">" not in link:
-        raise ValueError(f"link must be in angle brackets: {link!r}")
+        raise ValueError(f"XXlink must be in angle brackets: {link!r}XX")
     close = link.index(">")
     result: dict = {"url": link[1:close]}
     rest = link[close + 1:].strip()
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     result: dict = {"url": link[1:close]}
     rest = link[close + 1:].strip()
     if rest and not rest.startswith(";"):
-        raise ValueError("text after the closing bracket must start with a semicolon")
+        raise ValueError("XXtext after the closing bracket must start with a semicolonXX")
     for param in _split(rest, ";")[1:]:
         param = param.strip()
         if not param:
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         name, sep, value = param.partition("=")
         name = name.strip().lower()
         if not name:
-            raise ValueError("parameter with empty name")
+            raise ValueError("XXparameter with empty nameXX")
         if name in result:
             continue
         if not sep:
```

## mutant 83
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
 
 def parse_link(header: str) -> list[dict]:
     if not isinstance(header, str):
-        raise TypeError("header must be a str")
+        raise TypeError("XXheader must be a strXX")
     if not header.strip():
         return []
     return [_parse_one(part) for part in _split(header, ",")]
```
