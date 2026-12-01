# task244 / tests_hidden: 15 surviving mutants

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     if text.startswith("W/"):
         weak = True
         text = text[2:]
-    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
+    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or 'XX"XX' in text[1:-1]:
         raise ValueError(f"malformed entity tag: {text!r}")
     return weak, text[1:-1]
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     if text.startswith("W/"):
         weak = True
         text = text[2:]
-    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
+    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[2:-1]:
         raise ValueError(f"malformed entity tag: {text!r}")
     return weak, text[1:-1]
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     if text.startswith("W/"):
         weak = True
         text = text[2:]
-    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
+    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:+1]:
         raise ValueError(f"malformed entity tag: {text!r}")
     return weak, text[1:-1]
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     if text.startswith("W/"):
         weak = True
         text = text[2:]
-    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
+    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-2]:
         raise ValueError(f"malformed entity tag: {text!r}")
     return weak, text[1:-1]
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     if text.startswith("W/"):
         weak = True
         text = text[2:]
-    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
+    if len(text) < 2 and text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
         raise ValueError(f"malformed entity tag: {text!r}")
     return weak, text[1:-1]
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
         weak = True
         text = text[2:]
     if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
-        raise ValueError(f"malformed entity tag: {text!r}")
+        raise ValueError(f"XXmalformed entity tag: {text!r}XX")
     return weak, text[1:-1]
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 def _split_tags(header: str) -> list[str]:
     parts, buf, quoted = [], [], False
     for ch in header:
-        if ch == '"':
+        if ch == 'XX"XX':
             quoted = not quoted
         if ch == "," and not quoted:
             parts.append("".join(buf))
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     parts, buf, quoted = [], [], False
     for ch in header:
         if ch == '"':
-            quoted = not quoted
+            quoted =  quoted
         if ch == "," and not quoted:
             parts.append("".join(buf))
             buf = []
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     parts, buf, quoted = [], [], False
     for ch in header:
         if ch == '"':
-            quoted = not quoted
+            quoted = None
         if ch == "," and not quoted:
             parts.append("".join(buf))
             buf = []
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
 
 
 def parse_etags(header: str) -> list[tuple[bool, str]]:
-    if not isinstance(header, str) or not header.strip():
+    if not isinstance(header, str) and not header.strip():
         raise ValueError("empty header")
     if header.strip() == "*":
         return [(False, "*")]
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
 
 def parse_etags(header: str) -> list[tuple[bool, str]]:
     if not isinstance(header, str) or not header.strip():
-        raise ValueError("empty header")
+        raise ValueError("XXempty headerXX")
     if header.strip() == "*":
         return [(False, "*")]
     tags = []
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if not isinstance(header, str) or not header.strip():
         raise ValueError("empty header")
     if header.strip() == "*":
-        return [(False, "*")]
+        return [(True, "*")]
     tags = []
     for part in _split_tags(header):
         if part.strip() == "*":
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if not isinstance(header, str) or not header.strip():
         raise ValueError("empty header")
     if header.strip() == "*":
-        return [(False, "*")]
+        return [(False, "XX*XX")]
     tags = []
     for part in _split_tags(header):
         if part.strip() == "*":
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         return [(False, "*")]
     tags = []
     for part in _split_tags(header):
-        if part.strip() == "*":
+        if part.strip() == "XX*XX":
             raise ValueError("'*' cannot be mixed with entity tags")
         tags.append(_parse_tag(part))
     return tags
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     tags = []
     for part in _split_tags(header):
         if part.strip() == "*":
-            raise ValueError("'*' cannot be mixed with entity tags")
+            raise ValueError("XX'*' cannot be mixed with entity tagsXX")
         tags.append(_parse_tag(part))
     return tags
```
