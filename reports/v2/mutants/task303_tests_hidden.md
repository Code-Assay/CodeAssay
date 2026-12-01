# task303 / tests_hidden: 26 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _check(lines) -> None:
     if not isinstance(lines, list) or any(not isinstance(line, str) for line in lines):
-        raise TypeError("inputs must be lists of str")
+        raise TypeError("XXinputs must be lists of strXX")
 
 
 def line_diff(old: list, new: list) -> list:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     _check(old)
     _check(new)
     n, m = len(old), len(new)
-    table = [[0] * (m + 1) for _ in range(n + 1)]
+    table = [[1] * (m + 1) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     _check(old)
     _check(new)
     n, m = len(old), len(new)
-    table = [[0] * (m + 1) for _ in range(n + 1)]
+    table = [[0] * (m + 2) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     _check(old)
     _check(new)
     n, m = len(old), len(new)
-    table = [[0] * (m + 1) for _ in range(n + 1)]
+    table = [[0] * (m + 1) for _ in range(n + 2)]
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     _check(new)
     n, m = len(old), len(new)
     table = [[0] * (m + 1) for _ in range(n + 1)]
-    for i in range(n - 1, -1, -1):
+    for i in range(n - 2, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     _check(new)
     n, m = len(old), len(new)
     table = [[0] * (m + 1) for _ in range(n + 1)]
-    for i in range(n - 1, -1, -1):
+    for i in range(n - 1, +1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     _check(new)
     n, m = len(old), len(new)
     table = [[0] * (m + 1) for _ in range(n + 1)]
-    for i in range(n - 1, -1, -1):
+    for i in range(n - 1, -1, +1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     _check(new)
     n, m = len(old), len(new)
     table = [[0] * (m + 1) for _ in range(n + 1)]
-    for i in range(n - 1, -1, -1):
+    for i in range(n - 1, -1, -2):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     n, m = len(old), len(new)
     table = [[0] * (m + 1) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
-        for j in range(m - 1, -1, -1):
+        for j in range(m - 2, -1, -1):
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
             else:
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     n, m = len(old), len(new)
     table = [[0] * (m + 1) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
-        for j in range(m - 1, -1, -1):
+        for j in range(m - 1, +1, -1):
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
             else:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     n, m = len(old), len(new)
     table = [[0] * (m + 1) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
-        for j in range(m - 1, -1, -1):
+        for j in range(m - 1, -1, +1):
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
             else:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     n, m = len(old), len(new)
     table = [[0] * (m + 1) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
-        for j in range(m - 1, -1, -1):
+        for j in range(m - 1, -1, -2):
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
             else:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
     table = [[0] * (m + 1) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
-            if old[i] == new[j]:
+            if old[i] != new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
             else:
                 table[i][j] = max(table[i + 1][j], table[i][j + 1])
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
-                table[i][j] = table[i + 1][j + 1] + 1
+                table[i][j] = table[i - 1][j + 1] + 1
             else:
                 table[i][j] = max(table[i + 1][j], table[i][j + 1])
     out = []
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
-                table[i][j] = table[i + 1][j + 1] + 1
+                table[i][j] = table[i + 1][j - 1] + 1
             else:
                 table[i][j] = max(table[i + 1][j], table[i][j + 1])
     out = []
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
-                table[i][j] = table[i + 1][j + 1] + 1
+                table[i][j] = table[i + 1][j + 1] + 2
             else:
                 table[i][j] = max(table[i + 1][j], table[i][j + 1])
     out = []
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
             else:
-                table[i][j] = max(table[i + 1][j], table[i][j + 1])
+                table[i][j] = max(table[i - 1][j], table[i][j + 1])
     out = []
     i = j = 0
     while i < n and j < m:
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
             if old[i] == new[j]:
                 table[i][j] = table[i + 1][j + 1] + 1
             else:
-                table[i][j] = max(table[i + 1][j], table[i][j + 1])
+                table[i][j] = max(table[i + 1][j], table[i][j - 1])
     out = []
     i = j = 0
     while i < n and j < m:
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             out.append("  " + old[i])
             i += 1
             j += 1
-        elif table[i + 1][j] >= table[i][j + 1]:
+        elif table[i - 1][j] >= table[i][j + 1]:
             out.append("- " + old[i])
             i += 1
         else:
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             out.append("  " + old[i])
             i += 1
             j += 1
-        elif table[i + 1][j] >= table[i][j + 1]:
+        elif table[i + 1][j] > table[i][j + 1]:
             out.append("- " + old[i])
             i += 1
         else:
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             out.append("  " + old[i])
             i += 1
             j += 1
-        elif table[i + 1][j] >= table[i][j + 1]:
+        elif table[i + 1][j] >= table[i][j - 1]:
             out.append("- " + old[i])
             i += 1
         else:
```

## mutant 89
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
     result = []
     i = 0
     for entry in diff:
-        if not isinstance(entry, str) or len(entry) < 2:
+        if not isinstance(entry, str) and len(entry) < 2:
             raise ValueError("malformed diff entry")
         prefix, line = entry[:2], entry[2:]
         if prefix in ("  ", "- "):
```

## mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     i = 0
     for entry in diff:
         if not isinstance(entry, str) or len(entry) < 2:
-            raise ValueError("malformed diff entry")
+            raise ValueError("XXmalformed diff entryXX")
         prefix, line = entry[:2], entry[2:]
         if prefix in ("  ", "- "):
             if i >= len(old) or old[i] != line:
```

## mutant 100
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         prefix, line = entry[:2], entry[2:]
         if prefix in ("  ", "- "):
             if i >= len(old) or old[i] != line:
-                raise ValueError(f"diff does not match old at line {i}")
+                raise ValueError(f"XXdiff does not match old at line {i}XX")
             i += 1
             if prefix == "  ":
                 result.append(line)
```

## mutant 108
```diff
--- src/solution.py
+++ src/solution.py
@@ -57,7 +57,7 @@
         elif prefix == "+ ":
             result.append(line)
         else:
-            raise ValueError(f"unknown prefix {prefix!r}")
+            raise ValueError(f"XXunknown prefix {prefix!r}XX")
     if i != len(old):
         raise ValueError("old lines remain unconsumed")
     return result
```

## mutant 110
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,6 +59,6 @@
         else:
             raise ValueError(f"unknown prefix {prefix!r}")
     if i != len(old):
-        raise ValueError("old lines remain unconsumed")
+        raise ValueError("XXold lines remain unconsumedXX")
     return result
```
