# task299 / tests: 11 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _check(text) -> None:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
 
 
 def suffix_array(text: str) -> list:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     sa = list(range(n))
     k = 1
     while True:
-        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)  # noqa: E731
+        key = lambda i: (rank[i], rank[i + k] if i + k < n else -2)  # noqa: E731
         sa.sort(key=key)
         new_rank = [0] * n
         for j in range(1, n):
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         rank = new_rank
         if rank[sa[-1]] == n - 1:
             break
-        k *= 2
+        k = 2
     return sa
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 def lcp_array(text: str, sa: list) -> list:
     _check(text)
     n = len(text)
-    if n == 0:
+    if n == 1:
         return []
     pos = [0] * n
     for i, s in enumerate(sa):
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     n = len(text)
     if n == 0:
         return []
-    pos = [0] * n
+    pos = [1] * n
     for i, s in enumerate(sa):
         pos[s] = i
     lcp = [0] * n
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             h = 0
             continue
         j = sa[pos[i] - 1]
-        while i + h < n and j + h < n and text[i + h] == text[j + h]:
+        while i - h < n and j + h < n and text[i + h] == text[j + h]:
             h += 1
         lcp[pos[i]] = h
         if h:
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             h = 0
             continue
         j = sa[pos[i] - 1]
-        while i + h < n and j + h < n and text[i + h] == text[j + h]:
+        while i + h <= n and j + h < n and text[i + h] == text[j + h]:
             h += 1
         lcp[pos[i]] = h
         if h:
```

## mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     _check(text)
     sa = suffix_array(text)
     lcp = lcp_array(text, sa)
-    best_len, best_start = 0, 0
+    best_len, best_start = 0, 1
     for j in range(1, len(sa)):
         start = min(sa[j - 1], sa[j])
         if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
```

## mutant 88
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
     best_len, best_start = 0, 0
     for j in range(1, len(sa)):
         start = min(sa[j - 1], sa[j])
-        if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
+        if lcp[j] >= best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
             best_len, best_start = lcp[j], start
     return text[best_start:best_start + best_len]
```

## mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
     best_len, best_start = 0, 0
     for j in range(1, len(sa)):
         start = min(sa[j - 1], sa[j])
-        if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
+        if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start <= best_start):
             best_len, best_start = lcp[j], start
     return text[best_start:best_start + best_len]
```

## mutant 91
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
     best_len, best_start = 0, 0
     for j in range(1, len(sa)):
         start = min(sa[j - 1], sa[j])
-        if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
+        if lcp[j] > best_len or (lcp[j] == best_len or lcp[j] and start < best_start):
             best_len, best_start = lcp[j], start
     return text[best_start:best_start + best_len]
```
