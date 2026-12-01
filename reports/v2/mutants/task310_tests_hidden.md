# task310 / tests_hidden: 17 surviving mutants

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 DEFAULT_ABBREVIATIONS = frozenset({"mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc", "e.g", "i.e"})
-_TERMINALS = ".!?"
+_TERMINALS = "XX.!?XX"
 _CLOSERS = "\"')]"
 _OPENERS = "\"'(["
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 DEFAULT_ABBREVIATIONS = frozenset({"mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc", "e.g", "i.e"})
 _TERMINALS = ".!?"
-_CLOSERS = "\"')]"
+_CLOSERS = "XX\"')]XX"
 _OPENERS = "\"'(["
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 DEFAULT_ABBREVIATIONS = frozenset({"mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc", "e.g", "i.e"})
 _TERMINALS = ".!?"
 _CLOSERS = "\"')]"
-_OPENERS = "\"'(["
+_OPENERS = "XX\"'([XX"
 
 
 def _token_before(text: str, index: int) -> str:
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     end = index
     while end < len(text) and text[end] in _TERMINALS:
         end += 1
-    if text[index] == "." and end - index == 1:
+    if text[index] == "." or end - index == 1:
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index >= 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 1 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 0 and index - 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 0 and index + 2 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 0 and index + 1 <= len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 0 and index + 1 < len(text) and text[index + 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 0 and index + 1 < len(text) and text[index - 2].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
-        if len(raw) == 1 and raw.isupper():
+        if len(raw) == 1 or raw.isupper():
             return None
     while end < len(text) and text[end] in _CLOSERS:
         end += 1
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     if not text[end].isspace():
         return None
     after = end
-    while after < len(text) and text[after].isspace():
+    while after <= len(text) and text[after].isspace():
         after += 1
     if after >= len(text) or text[after].isupper() or text[after].isdigit() or text[after] in _OPENERS:
         return end
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     after = end
     while after < len(text) and text[after].isspace():
         after += 1
-    if after >= len(text) or text[after].isupper() or text[after].isdigit() or text[after] in _OPENERS:
+    if after > len(text) or text[after].isupper() or text[after].isdigit() or text[after] in _OPENERS:
         return end
     return None
```

## mutant 77
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 
 def split_sentences(text: str, abbreviations=DEFAULT_ABBREVIATIONS) -> list:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     sentences = []
     start = 0
     i = 0
```

## mutant 80
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     if not isinstance(text, str):
         raise TypeError("text must be a str")
     sentences = []
-    start = 0
+    start = None
     i = 0
     while i < len(text):
         if text[i] in _TERMINALS:
```

## mutant 81
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         raise TypeError("text must be a str")
     sentences = []
     start = 0
-    i = 0
+    i = 1
     while i < len(text):
         if text[i] in _TERMINALS:
             end = _is_boundary(text, i, abbreviations)
```
