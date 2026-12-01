# task357 / tests: 3 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class ReplicaReader:
     def __init__(self, primary, replicas: list, health) -> None:
         if not callable(health):
-            raise TypeError("health must be callable")
+            raise TypeError("XXhealth must be callableXX")
         self._primary = primary
         self._replicas = list(replicas)
         self._health = health
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     @staticmethod
     def _check_sql(sql) -> str:
         if not isinstance(sql, str):
-            raise TypeError("sql must be a str")
+            raise TypeError("XXsql must be a strXX")
         text = sql.strip()
         if not text.upper().startswith("SELECT") or ";" in text:
             raise ValueError("only single SELECT statements are allowed")
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
             raise TypeError("sql must be a str")
         text = sql.strip()
         if not text.upper().startswith("SELECT") or ";" in text:
-            raise ValueError("only single SELECT statements are allowed")
+            raise ValueError("XXonly single SELECT statements are allowedXX")
         return text
 
     def _count(self, source: str) -> None:
```
