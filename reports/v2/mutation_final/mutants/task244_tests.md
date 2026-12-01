# task244 / tests: 4 surviving mutants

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
