# task201 / tests_hidden: 6 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 
 class _Wrapper(Beverage):
-    extra = 0.0
+    extra = 1.0
 
     def __init__(self, beverage: Beverage) -> None:
         if not isinstance(beverage, Beverage):
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 
 class _Wrapper(Beverage):
-    extra = 0.0
+    extra = None
 
     def __init__(self, beverage: Beverage) -> None:
         if not isinstance(beverage, Beverage):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 
     def __init__(self, beverage: Beverage) -> None:
         if not isinstance(beverage, Beverage):
-            raise TypeError("can only wrap a Beverage")
+            raise TypeError("XXcan only wrap a BeverageXX")
         self._inner = beverage
 
     def name(self) -> str:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         return type(self).__name__
 
     def cost(self) -> float:
-        return round(self._inner.cost() + self.extra, 2)
+        return round(self._inner.cost() + self.extra, 3)
 
     def description(self) -> str:
         return f"{self._inner.description()}, {self.name()}"
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
 
 
 class Sugar(_Wrapper):
-    extra = 0.20
+    extra = 1.2
 
 
 class Syrup(_Wrapper):
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
 
 
 class Sugar(_Wrapper):
-    extra = 0.20
+    extra = None
 
 
 class Syrup(_Wrapper):
```
