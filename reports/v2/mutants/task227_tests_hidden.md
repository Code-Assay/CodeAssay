# task227 / tests_hidden: 2 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             self.remove(doc_id)
         counts = {}
         for token in _tokens(text):
-            counts[token] = counts.get(token, 0) + 1
+            counts[token] = counts.get(token, 1) + 1
         self._docs[doc_id] = counts
         for token, count in counts.items():
             self._postings.setdefault(token, {})[doc_id] = count
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             self.remove(doc_id)
         counts = {}
         for token in _tokens(text):
-            counts[token] = counts.get(token, 0) + 1
+            counts[token] = counts.get(token, 0) + 2
         self._docs[doc_id] = counts
         for token, count in counts.items():
             self._postings.setdefault(token, {})[doc_id] = count
```
