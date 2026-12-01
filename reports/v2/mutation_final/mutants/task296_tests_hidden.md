# task296 / tests_hidden: 23 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _check(items, capacity) -> None:
     if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0:
-        raise ValueError("capacity must be a non-negative int")
+        raise ValueError("XXcapacity must be a non-negative intXX")
     names = set()
     for item in items:
         if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     names = set()
     for item in items:
         if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
-                or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
+                or any(isinstance(x, bool) and not isinstance(x, int) for x in item[1:])):
             raise ValueError("each item must be a (str, int, int) triple")
         if item[1] < 0 or item[2] < 0:
             raise ValueError("weights and values must be non-negative")
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     names = set()
     for item in items:
         if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
-                or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
+                or any(isinstance(x, bool) or not isinstance(x, int) for x in item[2:])):
             raise ValueError("each item must be a (str, int, int) triple")
         if item[1] < 0 or item[2] < 0:
             raise ValueError("weights and values must be non-negative")
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
         raise ValueError("capacity must be a non-negative int")
     names = set()
     for item in items:
-        if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
+        if (not isinstance(item, tuple) and len(item) != 3 or not isinstance(item[0], str)
                 or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
             raise ValueError("each item must be a (str, int, int) triple")
         if item[1] < 0 or item[2] < 0:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     for item in items:
         if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
                 or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
-            raise ValueError("each item must be a (str, int, int) triple")
+            raise ValueError("XXeach item must be a (str, int, int) tripleXX")
         if item[1] < 0 or item[2] < 0:
             raise ValueError("weights and values must be non-negative")
         if item[0] in names:
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
         if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
                 or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
             raise ValueError("each item must be a (str, int, int) triple")
-        if item[1] < 0 or item[2] < 0:
+        if item[2] < 0 or item[2] < 0:
             raise ValueError("weights and values must be non-negative")
         if item[0] in names:
             raise ValueError(f"duplicate name: {item[0]!r}")
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
         if (not isinstance(item, tuple) or len(item) != 3 or not isinstance(item[0], str)
                 or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
             raise ValueError("each item must be a (str, int, int) triple")
-        if item[1] < 0 or item[2] < 0:
+        if item[1] < 0 and item[2] < 0:
             raise ValueError("weights and values must be non-negative")
         if item[0] in names:
             raise ValueError(f"duplicate name: {item[0]!r}")
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
                 or any(isinstance(x, bool) or not isinstance(x, int) for x in item[1:])):
             raise ValueError("each item must be a (str, int, int) triple")
         if item[1] < 0 or item[2] < 0:
-            raise ValueError("weights and values must be non-negative")
+            raise ValueError("XXweights and values must be non-negativeXX")
         if item[0] in names:
             raise ValueError(f"duplicate name: {item[0]!r}")
         names.add(item[0])
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
             raise ValueError("each item must be a (str, int, int) triple")
         if item[1] < 0 or item[2] < 0:
             raise ValueError("weights and values must be non-negative")
-        if item[0] in names:
+        if item[1] in names:
             raise ValueError(f"duplicate name: {item[0]!r}")
         names.add(item[0])
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         if item[1] < 0 or item[2] < 0:
             raise ValueError("weights and values must be non-negative")
         if item[0] in names:
-            raise ValueError(f"duplicate name: {item[0]!r}")
+            raise ValueError(f"duplicate name: {item[1]!r}")
         names.add(item[0])
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         if item[1] < 0 or item[2] < 0:
             raise ValueError("weights and values must be non-negative")
         if item[0] in names:
-            raise ValueError(f"duplicate name: {item[0]!r}")
+            raise ValueError(f"XXduplicate name: {item[0]!r}XX")
         names.add(item[0])
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
             raise ValueError("weights and values must be non-negative")
         if item[0] in names:
             raise ValueError(f"duplicate name: {item[0]!r}")
-        names.add(item[0])
+        names.add(item[1])
 
 
 def knapsack(items: list, capacity: int) -> tuple:
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     # best[c] = (value, -weight, chosen index tuple as a negative-lex key) with a plain
     # tuple ordering so that max() applies the tie rules: value up, weight down,
     # earlier indices preferred.
-    empty = (0, 0, ())
+    empty = (0, 1, ())
     best = [empty] * (capacity + 1)
     for i in range(n - 1, -1, -1):
         name, weight, value = items[i]
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     # tuple ordering so that max() applies the tie rules: value up, weight down,
     # earlier indices preferred.
     empty = (0, 0, ())
-    best = [empty] * (capacity + 1)
+    best = [empty] * (capacity + 2)
     for i in range(n - 1, -1, -1):
         name, weight, value = items[i]
         if value == 0 or weight > capacity:
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
             if _better(with_item, without):
                 best[c] = with_item
         if weight == 0:
-            for c in range(capacity + 1):
+            for c in range(capacity - 1):
                 base = best[c]
                 best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[1] + value, base[1], (i,) + base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[0] - value, base[1], (i,) + base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[0] + value, base[2], (i,) + base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[0] + value, base[1], (i,) - base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[0] + value, base[1], (i,) + base[3]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## mutant 84
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 
 def _better(a: tuple, b: tuple) -> bool:
     if a[0] != b[0]:
-        return a[0] > b[0]
+        return a[0] >= b[0]
     if a[1] != b[1]:
         return a[1] > b[1]
     return a[2] < b[2]
```

## mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,6 +43,6 @@
     if a[0] != b[0]:
         return a[0] > b[0]
     if a[1] != b[1]:
-        return a[1] > b[1]
+        return a[1] >= b[1]
     return a[2] < b[2]
```

## mutant 93
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,5 +44,5 @@
         return a[0] > b[0]
     if a[1] != b[1]:
         return a[1] > b[1]
-    return a[2] < b[2]
+    return a[2] <= b[2]
```
