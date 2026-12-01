# task321 / tests_hidden: 10 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     """Descriptor that computes a value once per instance and caches it."""
 
     def __init__(self, func: Callable[[Any], Any]) -> None:
-        if not callable(func):
+        if  callable(func):
             raise TypeError("func must be callable")
         self.func = func
         self.name = getattr(func, "__name__", "")
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
     def __init__(self, func: Callable[[Any], Any]) -> None:
         if not callable(func):
-            raise TypeError("func must be callable")
+            raise TypeError("XXfunc must be callableXX")
         self.func = func
         self.name = getattr(func, "__name__", "")
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         if not callable(func):
             raise TypeError("func must be callable")
         self.func = func
-        self.name = getattr(func, "__name__", "")
+        self.name = getattr(func, "XX__name__XX", "")
 
     def __set_name__(self, owner: type, name: str) -> None:
         self.name = name
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         if not callable(func):
             raise TypeError("func must be callable")
         self.func = func
-        self.name = getattr(func, "__name__", "")
+        self.name = getattr(func, "__name__", "XXXX")
 
     def __set_name__(self, owner: type, name: str) -> None:
         self.name = name
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         if not callable(func):
             raise TypeError("func must be callable")
         self.func = func
-        self.name = getattr(func, "__name__", "")
+        self.name = None
 
     def __set_name__(self, owner: type, name: str) -> None:
         self.name = name
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         self.name = name
 
     def _keys(self) -> tuple[str, str]:
-        return "_lazy_value_" + self.name, "_lazy_count_" + self.name
+        return "XX_lazy_value_XX" + self.name, "_lazy_count_" + self.name
 
     def __get__(self, instance: Any, owner: type | None = None) -> Any:
         if instance is None:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         return state[value_key]
 
     def __set__(self, instance: Any, value: Any) -> None:
-        raise AttributeError(f"cannot assign to lazy property {self.name!r}")
+        raise AttributeError(f"XXcannot assign to lazy property {self.name!r}XX")
 
     def __delete__(self, instance: Any) -> None:
         value_key, _ = self._keys()
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     def __delete__(self, instance: Any) -> None:
         value_key, _ = self._keys()
         if value_key not in instance.__dict__:
-            raise AttributeError(f"{self.name!r} is not cached")
+            raise AttributeError(f"XX{self.name!r} is not cachedXX")
         del instance.__dict__[value_key]
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
 
 def compute_count(instance: Any, name: str) -> int:
-    descriptor = None
+    descriptor = ""
     for klass in type(instance).__mro__:
         if name in vars(klass):
             descriptor = vars(klass)[name]
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,6 +43,6 @@
             descriptor = vars(klass)[name]
             break
     if not isinstance(descriptor, lazy_property):
-        raise AttributeError(f"{name!r} is not a lazy_property")
+        raise AttributeError(f"XX{name!r} is not a lazy_propertyXX")
     return instance.__dict__.get("_lazy_count_" + name, 0)
```
