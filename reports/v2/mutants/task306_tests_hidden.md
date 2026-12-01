# task306 / tests_hidden: 22 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"XXaXX", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "XXanXX", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "XXandXX", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "XXasXX", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "XXatXX", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "XXbutXX", "by", "for", "in", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "XXbyXX", "for", "in", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "XXforXX", "in", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "XXinXX", "of", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "XXofXX", "on", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "XXonXX", "or", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "XXorXX", "the", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "XXtheXX", "to"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "XXtoXX"})
 
 
 def _is_acronym(word: str) -> bool:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-DEFAULT_SMALL = frozenset({"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to"})
+DEFAULT_SMALL = None
 
 
 def _is_acronym(word: str) -> bool:
```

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

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     out = []
     for index, word in enumerate(words):
         first = index == 0
-        last = index == len(words) - 1
+        last = index == len(words) + 1
         after_colon = index > 0 and words[index - 1].endswith(":")
         parts = word.split("-")
         rendered = []
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     out = []
     for index, word in enumerate(words):
         first = index == 0
-        last = index == len(words) - 1
+        last = None
         after_colon = index > 0 and words[index - 1].endswith(":")
         parts = word.split("-")
         rendered = []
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

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         parts = word.split("-")
         rendered = []
         for p_index, part in enumerate(parts):
-            force = (first and p_index == 0) or (last and p_index == len(parts) - 1) or (after_colon and p_index == 0)
+            force = (first and p_index == 0) or (last and p_index == len(parts) + 1) or (after_colon and p_index == 0)
             rendered.append(_transform(part, small_words, force) if part else part)
         out.append("-".join(rendered))
     return " ".join(out)
```
