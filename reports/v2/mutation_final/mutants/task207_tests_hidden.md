# task207 / tests_hidden: 9 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         return _Binary(self, other, "AND", lambda a, b: a and b)
 
     def __or__(self, other: "Spec") -> "Spec":
-        return _Binary(self, other, "OR", lambda a, b: a or b)
+        return _Binary(self, other, "XXORXX", lambda a, b: a or b)
 
     def __invert__(self) -> "Spec":
         return _Not(self)
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         return _Binary(self, other, "AND", lambda a, b: a and b)
 
     def __or__(self, other: "Spec") -> "Spec":
-        return _Binary(self, other, "OR", lambda a, b: a or b)
+        return _Binary(self, other, "OR", lambda a, b: a and b)
 
     def __invert__(self) -> "Spec":
         return _Not(self)
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         return _Binary(self, other, "AND", lambda a, b: a and b)
 
     def __or__(self, other: "Spec") -> "Spec":
-        return _Binary(self, other, "OR", lambda a, b: a or b)
+        return _Binary(self, other, "OR", lambda a, b: None)
 
     def __invert__(self) -> "Spec":
         return _Not(self)
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
 class _Binary(Spec):
     def __init__(self, left: Spec, right: Spec, word: str, op) -> None:
         if not isinstance(left, Spec) or not isinstance(right, Spec):
-            raise TypeError("can only combine Spec with Spec")
+            raise TypeError("XXcan only combine Spec with SpecXX")
         self.left, self.right, self.word, self.op = left, right, word, op
 
     def is_satisfied_by(self, item: dict) -> bool:
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 
 
 class _FieldSpec(Spec):
-    symbol = ""
+    symbol = "XXXX"
 
     def __init__(self, field: str, value=None) -> None:
         self.field, self.value = field, value
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 
 
 class _FieldSpec(Spec):
-    symbol = ""
+    symbol = None
 
     def __init__(self, field: str, value=None) -> None:
         self.field, self.value = field, value
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -77,7 +77,7 @@
 
 
 class Contains(_FieldSpec):
-    symbol = "contains"
+    symbol = "XXcontainsXX"
 
     def test(self, actual) -> bool:
         return self.value in actual
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -77,7 +77,7 @@
 
 
 class Contains(_FieldSpec):
-    symbol = "contains"
+    symbol = None
 
     def test(self, actual) -> bool:
         return self.value in actual
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
     symbol = "contains"
 
     def test(self, actual) -> bool:
-        return self.value in actual
+        return self.value not in actual
 
 
 class HasKey(_FieldSpec):
```
