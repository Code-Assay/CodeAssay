# task345 / tests: 5 surviving mutants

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
