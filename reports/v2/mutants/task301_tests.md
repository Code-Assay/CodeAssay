# task301 / tests: 7 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-_ESCAPABLE = set("*`[]()\\")
+_ESCAPABLE = set("XX*`[]()\\XX")
 
 
 def _esc(text: str) -> str:
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-_ESCAPABLE = set("*`[]()\\")
+_ESCAPABLE = None
 
 
 def _esc(text: str) -> str:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 
 def render_inline(text: str) -> str:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     out: list = []            # rendered pieces; markers are placeholders until closed
     stack: list = []          # (marker, index in out) for open emphasis markers
     i, n = 0, len(text)
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
             i += 2
         elif ch == "`":
             end = text.find("`", i + 1)
-            if end < 0:
+            if end <= 0:
                 out.append("`")
                 i += 1
             else:
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
             i += 2
         elif ch == "`":
             end = text.find("`", i + 1)
-            if end < 0:
+            if end < 1:
                 out.append("`")
                 i += 1
             else:
```

## mutant 91
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         elif ch == "[":
             # look ahead only as far as the next bracket, so a run of unmatched
             # brackets costs one step each and the whole render stays linear
-            close = _scan_to(text, i + 1, "]", "[")
+            close = _scan_to(text, i + 1, "]", "XX[XX")
             if close is not None and text.startswith("(", close + 1):
                 end = _scan_to(text, close + 2, ")", "[]")
                 if end is not None:
```

## mutant 101
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
             # brackets costs one step each and the whole render stays linear
             close = _scan_to(text, i + 1, "]", "[")
             if close is not None and text.startswith("(", close + 1):
-                end = _scan_to(text, close + 2, ")", "[]")
+                end = _scan_to(text, close + 2, ")", "XX[]XX")
                 if end is not None:
                     out.append(f'<a href="{_attr(text[close + 2:end])}">{_esc(text[i + 1:close])}</a>')
                     i = end + 1
```
