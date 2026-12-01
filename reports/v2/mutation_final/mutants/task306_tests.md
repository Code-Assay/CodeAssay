# task306 / tests: 2 surviving mutants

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
