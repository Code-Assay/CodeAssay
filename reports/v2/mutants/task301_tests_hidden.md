# task301 / tests_hidden: 13 surviving mutants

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

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             end = text.find("`", i + 1)
             if end < 0:
                 out.append("`")
-                i += 1
+                i += 2
             else:
                 out.append("<code>" + _esc(text[i + 1:end]) + "</code>")
                 i = end + 1
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
                 out.append("<code>" + _esc(text[i + 1:end]) + "</code>")
                 i = end + 1
         elif ch == "*":
-            if stack and stack[-1][0] == "*":
+            if stack and stack[-1][1] == "*":
                 marker = "*"
             else:
                 marker = "**" if text.startswith("**", i) else "*"
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
                 out.append("<code>" + _esc(text[i + 1:end]) + "</code>")
                 i = end + 1
         elif ch == "*":
-            if stack and stack[-1][0] == "*":
+            if stack and stack[-1][0] == "XX*XX":
                 marker = "*"
             else:
                 marker = "**" if text.startswith("**", i) else "*"
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
                 i = end + 1
         elif ch == "*":
             if stack and stack[-1][0] == "*":
-                marker = "*"
+                marker = "XX*XX"
             else:
                 marker = "**" if text.startswith("**", i) else "*"
             if stack and stack[-1][0] == marker:
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
                 i = end + 1
         elif ch == "*":
             if stack and stack[-1][0] == "*":
-                marker = "*"
+                marker = None
             else:
                 marker = "**" if text.startswith("**", i) else "*"
             if stack and stack[-1][0] == marker:
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
                 marker = "**" if text.startswith("**", i) else "*"
             if stack and stack[-1][0] == marker:
                 _, pos = stack.pop()
-                tag = "strong" if marker == "**" else "em"
+                tag = "strong" if marker == "**" else "XXemXX"
                 out[pos] = f"<{tag}>"
                 out.append(f"</{tag}>")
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
