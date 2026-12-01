# task309 / tests_hidden: 13 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 def osa_distance(a: str, b: str) -> int:
-    if not isinstance(a, str) or not isinstance(b, str):
+    if not isinstance(a, str) and not isinstance(b, str):
         raise TypeError("inputs must be str")
     n, m = len(a), len(b)
     d = [[0] * (m + 1) for _ in range(n + 1)]
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def osa_distance(a: str, b: str) -> int:
     if not isinstance(a, str) or not isinstance(b, str):
-        raise TypeError("inputs must be str")
+        raise TypeError("XXinputs must be strXX")
     n, m = len(a), len(b)
     d = [[0] * (m + 1) for _ in range(n + 1)]
     for i in range(n + 1):
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
     if not isinstance(a, str) or not isinstance(b, str):
         raise TypeError("inputs must be str")
     n, m = len(a), len(b)
-    d = [[0] * (m + 1) for _ in range(n + 1)]
+    d = [[1] * (m + 1) for _ in range(n + 1)]
     for i in range(n + 1):
         d[i][0] = i
     for j in range(m + 1):
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
     if not isinstance(a, str) or not isinstance(b, str):
         raise TypeError("inputs must be str")
     n, m = len(a), len(b)
-    d = [[0] * (m + 1) for _ in range(n + 1)]
+    d = [[0] * (m + 2) for _ in range(n + 1)]
     for i in range(n + 1):
         d[i][0] = i
     for j in range(m + 1):
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
     if not isinstance(a, str) or not isinstance(b, str):
         raise TypeError("inputs must be str")
     n, m = len(a), len(b)
-    d = [[0] * (m + 1) for _ in range(n + 1)]
+    d = [[0] * (m + 1) for _ in range(n + 2)]
     for i in range(n + 1):
         d[i][0] = i
     for j in range(m + 1):
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
     for i in range(1, n + 1):
         for j in range(1, m + 1):
             cost = 0 if a[i - 1] == b[j - 1] else 1
-            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
+            d[i][j] = min(d[i - 1][j] + 2, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
             if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                 d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
     return d[n][m]
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         for j in range(1, m + 1):
             cost = 0 if a[i - 1] == b[j - 1] else 1
             d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
-            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
+            if i >= 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                 d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
     return d[n][m]
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         for j in range(1, m + 1):
             cost = 0 if a[i - 1] == b[j - 1] else 1
             d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
-            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
+            if i > 1 and j >= 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                 d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
     return d[n][m]
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 
 def similarity(a: str, b: str) -> float:
-    if not isinstance(a, str) or not isinstance(b, str):
+    if not isinstance(a, str) and not isinstance(b, str):
         raise TypeError("inputs must be str")
     longest = max(len(a), len(b))
     if longest == 0:
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
 def similarity(a: str, b: str) -> float:
     if not isinstance(a, str) or not isinstance(b, str):
-        raise TypeError("inputs must be str")
+        raise TypeError("XXinputs must be strXX")
     longest = max(len(a), len(b))
     if longest == 0:
         return 1.0
```

## mutant 87
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 
 def closest(word: str, candidates: list, max_distance: int) -> list:
     if not isinstance(word, str) or not isinstance(candidates, list) or any(not isinstance(c, str) for c in candidates):
-        raise TypeError("word must be a str and candidates a list of str")
+        raise TypeError("XXword must be a str and candidates a list of strXX")
     if isinstance(max_distance, bool) or not isinstance(max_distance, int) or max_distance < 0:
         raise ValueError("max_distance must be a non-negative int")
     scored = []
```

## mutant 91
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 def closest(word: str, candidates: list, max_distance: int) -> list:
     if not isinstance(word, str) or not isinstance(candidates, list) or any(not isinstance(c, str) for c in candidates):
         raise TypeError("word must be a str and candidates a list of str")
-    if isinstance(max_distance, bool) or not isinstance(max_distance, int) or max_distance < 0:
+    if isinstance(max_distance, bool) and not isinstance(max_distance, int) or max_distance < 0:
         raise ValueError("max_distance must be a non-negative int")
     scored = []
     for index, candidate in enumerate(candidates):
```

## mutant 92
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     if not isinstance(word, str) or not isinstance(candidates, list) or any(not isinstance(c, str) for c in candidates):
         raise TypeError("word must be a str and candidates a list of str")
     if isinstance(max_distance, bool) or not isinstance(max_distance, int) or max_distance < 0:
-        raise ValueError("max_distance must be a non-negative int")
+        raise ValueError("XXmax_distance must be a non-negative intXX")
     scored = []
     for index, candidate in enumerate(candidates):
         distance = osa_distance(word, candidate)
```
