# task345 / tests_hidden: 10 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     def __init__(self, conn, migrations: list) -> None:
         seen = set()
         for item in migrations:
-            if (not isinstance(item, tuple) or len(item) != 2 or not isinstance(item[0], str)
+            if (not isinstance(item, tuple) or len(item) != 2 or not isinstance(item[1], str)
                     or not isinstance(item[1], str) or not item[0]):
                 raise ValueError("each migration must be a (name, sql) pair of non-empty str")
             if item[0] in seen:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     def __init__(self, conn, migrations: list) -> None:
         seen = set()
         for item in migrations:
-            if (not isinstance(item, tuple) or len(item) != 2 or not isinstance(item[0], str)
+            if (not isinstance(item, tuple) and len(item) != 2 or not isinstance(item[0], str)
                     or not isinstance(item[1], str) or not item[0]):
                 raise ValueError("each migration must be a (name, sql) pair of non-empty str")
             if item[0] in seen:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         for item in migrations:
             if (not isinstance(item, tuple) or len(item) != 2 or not isinstance(item[0], str)
                     or not isinstance(item[1], str) or not item[0]):
-                raise ValueError("each migration must be a (name, sql) pair of non-empty str")
+                raise ValueError("XXeach migration must be a (name, sql) pair of non-empty strXX")
             if item[0] in seen:
                 raise ValueError(f"duplicate migration name {item[0]!r}")
             seen.add(item[0])
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
                     or not isinstance(item[1], str) or not item[0]):
                 raise ValueError("each migration must be a (name, sql) pair of non-empty str")
             if item[0] in seen:
-                raise ValueError(f"duplicate migration name {item[0]!r}")
+                raise ValueError(f"duplicate migration name {item[1]!r}")
             seen.add(item[0])
         self._conn = conn
         self._migrations = list(migrations)
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
                     or not isinstance(item[1], str) or not item[0]):
                 raise ValueError("each migration must be a (name, sql) pair of non-empty str")
             if item[0] in seen:
-                raise ValueError(f"duplicate migration name {item[0]!r}")
+                raise ValueError(f"XXduplicate migration name {item[0]!r}XX")
             seen.add(item[0])
         self._conn = conn
         self._migrations = list(migrations)
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         return applied
 
     def pending(self) -> list:
-        recorded = self._recorded()
+        recorded = None
         return [name for name, _ in self._migrations if name not in recorded]
 
     def status(self) -> list:
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
 
     def pending(self) -> list:
         recorded = self._recorded()
-        return [name for name, _ in self._migrations if name not in recorded]
+        return [name for name, _ in self._migrations if name  in recorded]
 
     def status(self) -> list:
         recorded = self._recorded()
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         return [(name, name in recorded) for name, _ in self._migrations]
 
     def applied_at(self, name: str) -> int:
-        recorded = self._recorded()
+        recorded = None
         if name not in recorded:
             raise KeyError(name)
         return recorded[name][1]
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
 
     def applied_at(self, name: str) -> int:
         recorded = self._recorded()
-        if name not in recorded:
+        if name  in recorded:
             raise KeyError(name)
         return recorded[name][1]
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,5 +63,5 @@
         recorded = self._recorded()
         if name not in recorded:
             raise KeyError(name)
-        return recorded[name][1]
+        return recorded[name][2]
```
