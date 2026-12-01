# task357 / tests_hidden: 8 surviving mutants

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

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         self._primary = primary
         self._replicas = list(replicas)
         self._health = health
-        self._next = 0
+        self._next = 1
         self._stats: dict = {}
         self.failures: list = []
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

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         params = tuple(params)
         n = len(self._replicas)
         for offset in range(n):
-            index = (self._next + offset) % n
+            index = (self._next - offset) % n
             conn = self._replicas[index]
             if not self._health(conn):
                 continue
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
             index = (self._next + offset) % n
             conn = self._replicas[index]
             if not self._health(conn):
-                continue
+                break
             try:
                 rows = conn.execute(text, params).fetchall()
             except sqlite3.Error as exc:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
                 rows = conn.execute(text, params).fetchall()
             except sqlite3.Error as exc:
                 self.failures.append((index, str(exc)))
-                continue
+                break
             self._next = (index + 1) % n
             self._count(f"replica{index}")
             return rows
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
             except sqlite3.Error as exc:
                 self.failures.append((index, str(exc)))
                 continue
-            self._next = (index + 1) % n
+            self._next = (index - 1) % n
             self._count(f"replica{index}")
             return rows
         rows = self._primary.execute(text, params).fetchall()
```
