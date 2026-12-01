# task310 / tests: 10 surviving mutants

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
