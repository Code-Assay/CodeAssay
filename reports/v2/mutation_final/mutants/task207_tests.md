# task207 / tests: 3 surviving mutants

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
