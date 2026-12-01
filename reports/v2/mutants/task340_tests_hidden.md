# task340 / tests_hidden: 21 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _check(value, fails) -> None:
     if not callable(fails):
-        raise TypeError("fails must be callable")
+        raise TypeError("XXfails must be callableXX")
     if isinstance(value, bool) or not isinstance(value, int):
         raise TypeError("value must be an int")
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 def _check(value, fails) -> None:
     if not callable(fails):
         raise TypeError("fails must be callable")
-    if isinstance(value, bool) or not isinstance(value, int):
+    if isinstance(value, bool) and not isinstance(value, int):
         raise TypeError("value must be an int")
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
     if not callable(fails):
         raise TypeError("fails must be callable")
     if isinstance(value, bool) or not isinstance(value, int):
-        raise TypeError("value must be an int")
+        raise TypeError("XXvalue must be an intXX")
 
 
 def _halve(current: int) -> int:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _halve(current: int) -> int:
-    return current // 2 if current >= 0 else -((-current) // 2)
+    return current // 2 if current > 0 else -((-current) // 2)
 
 
 def _step(current: int) -> int:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _halve(current: int) -> int:
-    return current // 2 if current >= 0 else -((-current) // 2)
+    return current // 2 if current >= 1 else -((-current) // 2)
 
 
 def _step(current: int) -> int:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _halve(current: int) -> int:
-    return current // 2 if current >= 0 else -((-current) // 2)
+    return current // 2 if current >= 0 else +((-current) // 2)
 
 
 def _step(current: int) -> int:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _halve(current: int) -> int:
-    return current // 2 if current >= 0 else -((-current) // 2)
+    return current // 2 if current >= 0 else -((+current) // 2)
 
 
 def _step(current: int) -> int:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _halve(current: int) -> int:
-    return current // 2 if current >= 0 else -((-current) // 2)
+    return current // 2 if current >= 0 else -((-current) / 2)
 
 
 def _step(current: int) -> int:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _halve(current: int) -> int:
-    return current // 2 if current >= 0 else -((-current) // 2)
+    return current // 2 if current >= 0 else -((-current) // 3)
 
 
 def _step(current: int) -> int:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 
 def _step(current: int) -> int:
-    if current > 0:
+    if current >= 0:
         return current - 1
     if current < 0:
         return current + 1
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 
 def _step(current: int) -> int:
-    if current > 0:
+    if current > 1:
         return current - 1
     if current < 0:
         return current + 1
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 def _step(current: int) -> int:
     if current > 0:
         return current - 1
-    if current < 0:
+    if current <= 0:
         return current + 1
     return current
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 def _step(current: int) -> int:
     if current > 0:
         return current - 1
-    if current < 0:
+    if current < 1:
         return current + 1
     return current
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     if current > 0:
         return current - 1
     if current < 0:
-        return current + 1
+        return current - 1
     return current
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     if current > 0:
         return current - 1
     if current < 0:
-        return current + 1
+        return current + 2
     return current
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         return bool(fails(candidate))
 
     if not check(value):
-        raise ValueError("fails(value) must be True")
+        raise ValueError("XXfails(value) must be TrueXX")
     current = value
     while True:
         candidate = _halve(current)
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
 
 def shrink_list(items: list, fails) -> list:
     if not callable(fails):
-        raise TypeError("fails must be callable")
+        raise TypeError("XXfails must be callableXX")
     current = list(items)
     if not fails(current):
         raise ValueError("fails(items) must be True")
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         raise TypeError("fails must be callable")
     current = list(items)
     if not fails(current):
-        raise ValueError("fails(items) must be True")
+        raise ValueError("XXfails(items) must be TrueXX")
     removed = True
     while removed:
         removed = False
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         raise ValueError("fails(items) must be True")
     removed = True
     while removed:
-        removed = False
+        removed = None
         size = len(current) // 2
         while size >= 1 and not removed:
             for start in range(0, len(current), size):
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
     removed = True
     while removed:
         removed = False
-        size = len(current) // 2
+        size = len(current) // 3
         while size >= 1 and not removed:
             for start in range(0, len(current), size):
                 candidate = current[:start] + current[start + size:]
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
                 if fails(candidate):
                     current = candidate
                     removed = True
-                    break
+                    continue
             size //= 2
     for index, element in enumerate(current):
         if isinstance(element, int) and not isinstance(element, bool):
```
