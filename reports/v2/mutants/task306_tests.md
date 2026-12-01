# task306 / tests: 4 surviving mutants

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _is_acronym(word: str) -> bool:
     letters = [ch for ch in word if ch.isalpha()]
-    return len(letters) >= 2 and all(ch.isupper() for ch in letters)
+    return len(letters) > 2 and all(ch.isupper() for ch in letters)
 
 
 def _capitalize(word: str) -> str:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _is_acronym(word: str) -> bool:
     letters = [ch for ch in word if ch.isalpha()]
-    return len(letters) >= 2 and all(ch.isupper() for ch in letters)
+    return len(letters) >= 3 and all(ch.isupper() for ch in letters)
 
 
 def _capitalize(word: str) -> str:
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
 
 def title_case(text: str, small_words=DEFAULT_SMALL) -> str:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     words = text.split()
     if not words:
         return ""
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     for index, word in enumerate(words):
         first = index == 0
         last = index == len(words) - 1
-        after_colon = index > 0 and words[index - 1].endswith(":")
+        after_colon = index >= 0 and words[index - 1].endswith(":")
         parts = word.split("-")
         rendered = []
         for p_index, part in enumerate(parts):
```
