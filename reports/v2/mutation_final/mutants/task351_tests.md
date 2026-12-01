# task351 / tests: 18 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _q(name) -> str:
     if not isinstance(name, str) or not _IDENT.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return '"' + name + '"'
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         self._src, self._g, self._v = _q(source), _q(group_column), _q(value_column)
         columns = {row[1] for row in conn.execute(f"PRAGMA table_info({self._src})")}
         if not columns or group_column not in columns or value_column not in columns:
-            raise ValueError("source table must exist with the given columns")
+            raise ValueError("XXsource table must exist with the given columnsXX")
         self._sum = _q(source + "_summary")
         conn.execute(f"CREATE TABLE IF NOT EXISTS {self._sum} (group_key TEXT PRIMARY KEY, total REAL NOT NULL, count INTEGER NOT NULL)")
         if not conn.in_transaction:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
             raise ValueError("source table must exist with the given columns")
         self._sum = _q(source + "_summary")
         conn.execute(f"CREATE TABLE IF NOT EXISTS {self._sum} (group_key TEXT PRIMARY KEY, total REAL NOT NULL, count INTEGER NOT NULL)")
-        if not conn.in_transaction:
+        if  conn.in_transaction:
             conn.commit()
 
     def _aggregate(self) -> dict:
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
             if started:
                 self._conn.rollback()
             else:
-                self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
+                self._conn.execute("XXROLLBACK TO SAVEPOINT summary_writeXX")
                 self._conn.execute("RELEASE SAVEPOINT summary_write")
             raise
         return len(groups)
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
                 self._conn.rollback()
             else:
                 self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
-                self._conn.execute("RELEASE SAVEPOINT summary_write")
+                self._conn.execute("XXRELEASE SAVEPOINT summary_writeXX")
             raise
         return len(groups)
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
 
     def record(self, group_key: str, value) -> int:
         if not isinstance(group_key, str):
-            raise ValueError("group_key must be a str")
+            raise ValueError("XXgroup_key must be a strXX")
         if isinstance(value, bool) or not isinstance(value, (int, float)):
             raise TypeError("value must be a number")
         started = not self._conn.in_transaction
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
         if not isinstance(group_key, str):
             raise ValueError("group_key must be a str")
         if isinstance(value, bool) or not isinstance(value, (int, float)):
-            raise TypeError("value must be a number")
+            raise TypeError("XXvalue must be a numberXX")
         started = not self._conn.in_transaction
         self._conn.execute("BEGIN" if started else "SAVEPOINT summary_write")
         try:
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
             raise ValueError("group_key must be a str")
         if isinstance(value, bool) or not isinstance(value, (int, float)):
             raise TypeError("value must be a number")
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("BEGIN" if started else "SAVEPOINT summary_write")
         try:
             cur = self._conn.execute(f"INSERT INTO {self._src} ({self._g}, {self._v}) VALUES (?, ?)", (group_key, value))
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
             if started:
                 self._conn.rollback()
             else:
-                self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
+                self._conn.execute("XXROLLBACK TO SAVEPOINT summary_writeXX")
                 self._conn.execute("RELEASE SAVEPOINT summary_write")
             raise
         return cur.lastrowid
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -71,7 +71,7 @@
                 self._conn.rollback()
             else:
                 self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
-                self._conn.execute("RELEASE SAVEPOINT summary_write")
+                self._conn.execute("XXRELEASE SAVEPOINT summary_writeXX")
             raise
         return cur.lastrowid
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
         if row is None:
             return False
         group_key, value = str(row[0]), (None if row[1] is None else float(row[1]))
-        started = not self._conn.in_transaction
+        started =  self._conn.in_transaction
         self._conn.execute("BEGIN" if started else "SAVEPOINT summary_write")
         try:
             self._conn.execute(f"DELETE FROM {self._src} WHERE rowid = ?", (rowid,))
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
         if row is None:
             return False
         group_key, value = str(row[0]), (None if row[1] is None else float(row[1]))
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("BEGIN" if started else "SAVEPOINT summary_write")
         try:
             self._conn.execute(f"DELETE FROM {self._src} WHERE rowid = ?", (rowid,))
```

## mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,7 +81,7 @@
             return False
         group_key, value = str(row[0]), (None if row[1] is None else float(row[1]))
         started = not self._conn.in_transaction
-        self._conn.execute("BEGIN" if started else "SAVEPOINT summary_write")
+        self._conn.execute("BEGIN" if started else "XXSAVEPOINT summary_writeXX")
         try:
             self._conn.execute(f"DELETE FROM {self._src} WHERE rowid = ?", (rowid,))
             if value is not None:
```

## mutant 81
```diff
--- src/solution.py
+++ src/solution.py
@@ -91,7 +91,7 @@
             if started:
                 self._conn.commit()
             else:
-                self._conn.execute("RELEASE SAVEPOINT summary_write")
+                self._conn.execute("XXRELEASE SAVEPOINT summary_writeXX")
         except Exception:
             if started:
                 self._conn.rollback()
```

## mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -96,7 +96,7 @@
             if started:
                 self._conn.rollback()
             else:
-                self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
+                self._conn.execute("XXROLLBACK TO SAVEPOINT summary_writeXX")
                 self._conn.execute("RELEASE SAVEPOINT summary_write")
             raise
         return True
```

## mutant 83
```diff
--- src/solution.py
+++ src/solution.py
@@ -97,7 +97,7 @@
                 self._conn.rollback()
             else:
                 self._conn.execute("ROLLBACK TO SAVEPOINT summary_write")
-                self._conn.execute("RELEASE SAVEPOINT summary_write")
+                self._conn.execute("XXRELEASE SAVEPOINT summary_writeXX")
             raise
         return True
```

## mutant 98
```diff
--- src/solution.py
+++ src/solution.py
@@ -112,5 +112,5 @@
         fresh = self._aggregate()
         if set(stored) != set(fresh):
             return False
-        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
+        return all(abs(stored[g][0] - fresh[g][0]) < 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
```

## mutant 99
```diff
--- src/solution.py
+++ src/solution.py
@@ -112,5 +112,5 @@
         fresh = self._aggregate()
         if set(stored) != set(fresh):
             return False
-        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
+        return all(abs(stored[g][0] - fresh[g][0]) <= 2e-09 and stored[g][1] == fresh[g][1] for g in fresh)
```
