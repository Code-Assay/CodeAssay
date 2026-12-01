# task305 / tests_hidden: 10 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 def _check(words, width) -> None:
-    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
+    if isinstance(width, bool) or not isinstance(width, int) or width <= 1:
         raise ValueError("width must be an int >= 1")
     for word in words:
         if not isinstance(word, str):
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 def _check(words, width) -> None:
-    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
+    if isinstance(width, bool) or not isinstance(width, int) or width < 2:
         raise ValueError("width must be an int >= 1")
     for word in words:
         if not isinstance(word, str):
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 def _check(words, width) -> None:
-    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
+    if isinstance(width, bool) and not isinstance(width, int) or width < 1:
         raise ValueError("width must be an int >= 1")
     for word in words:
         if not isinstance(word, str):
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _check(words, width) -> None:
     if isinstance(width, bool) or not isinstance(width, int) or width < 1:
-        raise ValueError("width must be an int >= 1")
+        raise ValueError("XXwidth must be an int >= 1XX")
     for word in words:
         if not isinstance(word, str):
             raise TypeError("words must be str")
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
         raise ValueError("width must be an int >= 1")
     for word in words:
         if not isinstance(word, str):
-            raise TypeError("words must be str")
+            raise TypeError("XXwords must be strXX")
         if not word or any(ch.isspace() for ch in word):
             raise ValueError(f"invalid word: {word!r}")
         if len(word) > width:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     for word in words:
         if not isinstance(word, str):
             raise TypeError("words must be str")
-        if not word or any(ch.isspace() for ch in word):
+        if not word and any(ch.isspace() for ch in word):
             raise ValueError(f"invalid word: {word!r}")
         if len(word) > width:
             raise ValueError(f"word longer than width: {word!r}")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
         if not isinstance(word, str):
             raise TypeError("words must be str")
         if not word or any(ch.isspace() for ch in word):
-            raise ValueError(f"invalid word: {word!r}")
+            raise ValueError(f"XXinvalid word: {word!r}XX")
         if len(word) > width:
             raise ValueError(f"word longer than width: {word!r}")
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         if not word or any(ch.isspace() for ch in word):
             raise ValueError(f"invalid word: {word!r}")
         if len(word) > width:
-            raise ValueError(f"word longer than width: {word!r}")
+            raise ValueError(f"XXword longer than width: {word!r}XX")
 
 
 def _pad_line(line_words: list, width: int) -> str:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     current: list = []
     current_len = 0
     for word in words:
-        needed = current_len + len(word) + (len(current) if current else 0)
+        needed = current_len + len(word) + (len(current) if current else 1)
         if current and needed > width:
             lines.append(_pad_line(current, width))
             current, current_len = [], 0
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
         needed = current_len + len(word) + (len(current) if current else 0)
         if current and needed > width:
             lines.append(_pad_line(current, width))
-            current, current_len = [], 0
+            current, current_len = [], 1
         current.append(word)
         current_len += len(word)
     if current:
```
