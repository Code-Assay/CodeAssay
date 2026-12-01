# task300 / tests_hidden: 21 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-WHITESPACE = " \t\n"
+WHITESPACE = "XX \t\nXX"
 
 
 def split_words(text: str) -> list:
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-WHITESPACE = " \t\n"
+WHITESPACE = None
 
 
 def split_words(text: str) -> list:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def split_words(text: str) -> list:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     words: list = []
     buf: list = []
     in_word = False
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
         raise TypeError("text must be a str")
     words: list = []
     buf: list = []
-    in_word = False
+    in_word = None
     i = 0
     n = len(text)
     while i < n:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
                 buf, in_word = [], False
             i += 1
         elif ch == "#" and not in_word:
-            while i < n and text[i] != "\n":
+            while i < n and text[i] != "XX\nXX":
                 i += 1
         elif ch == "'":
             end = text.find("'", i + 1)
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
             i += 1
         elif ch == "#" and not in_word:
             while i < n and text[i] != "\n":
-                i += 1
+                i += 2
         elif ch == "'":
             end = text.find("'", i + 1)
             if end < 0:
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
             while i < n and text[i] != "\n":
                 i += 1
         elif ch == "'":
-            end = text.find("'", i + 1)
+            end = text.find("'", i + 2)
             if end < 0:
                 raise ValueError("unterminated single quote")
             buf.append(text[i + 1:end])
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
                 i += 1
         elif ch == "'":
             end = text.find("'", i + 1)
-            if end < 0:
+            if end <= 0:
                 raise ValueError("unterminated single quote")
             buf.append(text[i + 1:end])
             in_word = True
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
                 i += 1
         elif ch == "'":
             end = text.find("'", i + 1)
-            if end < 0:
+            if end < 1:
                 raise ValueError("unterminated single quote")
             buf.append(text[i + 1:end])
             in_word = True
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         elif ch == "'":
             end = text.find("'", i + 1)
             if end < 0:
-                raise ValueError("unterminated single quote")
+                raise ValueError("XXunterminated single quoteXX")
             buf.append(text[i + 1:end])
             in_word = True
             i = end + 1
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
             in_word = True
             while True:
                 if i >= n:
-                    raise ValueError("unterminated double quote")
+                    raise ValueError("XXunterminated double quoteXX")
                 c = text[i]
                 if c == "\\" and i + 1 < n and text[i + 1] in '"\\':
                     buf.append(text[i + 1])
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
                 if i >= n:
                     raise ValueError("unterminated double quote")
                 c = text[i]
-                if c == "\\" and i + 1 < n and text[i + 1] in '"\\':
+                if c == "\\" and i - 1 < n and text[i + 1] in '"\\':
                     buf.append(text[i + 1])
                     i += 2
                 elif c == '"':
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
                 if i >= n:
                     raise ValueError("unterminated double quote")
                 c = text[i]
-                if c == "\\" and i + 1 < n and text[i + 1] in '"\\':
+                if c == "\\" and i + 2 < n and text[i + 1] in '"\\':
                     buf.append(text[i + 1])
                     i += 2
                 elif c == '"':
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
                 if i >= n:
                     raise ValueError("unterminated double quote")
                 c = text[i]
-                if c == "\\" and i + 1 < n and text[i + 1] in '"\\':
+                if c == "\\" and i + 1 <= n and text[i + 1] in '"\\':
                     buf.append(text[i + 1])
                     i += 2
                 elif c == '"':
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
                 if i >= n:
                     raise ValueError("unterminated double quote")
                 c = text[i]
-                if c == "\\" and i + 1 < n and text[i + 1] in '"\\':
+                if c == "\\" and i + 1 < n and text[i + 1] in 'XX"\\XX':
                     buf.append(text[i + 1])
                     i += 2
                 elif c == '"':
```

## mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
                     buf.append(c)
                     i += 1
         elif ch == "\\":
-            if i + 1 >= n:
+            if i - 1 >= n:
                 raise ValueError("trailing backslash")
             buf.append(text[i + 1])
             in_word = True
```

## mutant 86
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
                     buf.append(c)
                     i += 1
         elif ch == "\\":
-            if i + 1 >= n:
+            if i + 2 >= n:
                 raise ValueError("trailing backslash")
             buf.append(text[i + 1])
             in_word = True
```

## mutant 87
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
                     buf.append(c)
                     i += 1
         elif ch == "\\":
-            if i + 1 >= n:
+            if i + 1 > n:
                 raise ValueError("trailing backslash")
             buf.append(text[i + 1])
             in_word = True
```

## mutant 88
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
                     i += 1
         elif ch == "\\":
             if i + 1 >= n:
-                raise ValueError("trailing backslash")
+                raise ValueError("XXtrailing backslashXX")
             buf.append(text[i + 1])
             in_word = True
             i += 2
```

## mutant 91
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
             if i + 1 >= n:
                 raise ValueError("trailing backslash")
             buf.append(text[i + 1])
-            in_word = True
+            in_word = False
             i += 2
         else:
             buf.append(ch)
```

## mutant 92
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
             if i + 1 >= n:
                 raise ValueError("trailing backslash")
             buf.append(text[i + 1])
-            in_word = True
+            in_word = None
             i += 2
         else:
             buf.append(ch)
```
