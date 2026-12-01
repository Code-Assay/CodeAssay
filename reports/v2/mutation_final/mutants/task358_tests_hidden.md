# task358 / tests_hidden: 7 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
         conn.execute("CREATE TABLE IF NOT EXISTS nodes (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)")
         conn.execute("CREATE TABLE IF NOT EXISTS closure (ancestor INTEGER NOT NULL, descendant INTEGER NOT NULL, "
                      "depth INTEGER NOT NULL, PRIMARY KEY(ancestor, descendant))")
-        if not conn.in_transaction:
+        if  conn.in_transaction:
             conn.commit()
 
     def _exists(self, node_id) -> None:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             raise KeyError(node_id)
 
     def _write(self, work):
-        started = not self._conn.in_transaction
+        started =  self._conn.in_transaction
         self._conn.execute("SAVEPOINT tree_write")
         try:
             result = work()
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             raise KeyError(node_id)
 
     def _write(self, work):
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT tree_write")
         try:
             result = work()
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
             result = work()
         except Exception:
             self._conn.execute("ROLLBACK TO SAVEPOINT tree_write")
-            self._conn.execute("RELEASE SAVEPOINT tree_write")
+            self._conn.execute("XXRELEASE SAVEPOINT tree_writeXX")
             if started:
                 self._conn.commit()
             raise
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 
     def add(self, name: str, parent_id=None) -> int:
         if not isinstance(name, str) or not name:
-            raise ValueError("name must be a non-empty str")
+            raise ValueError("XXname must be a non-empty strXX")
         if parent_id is not None:
             self._exists(parent_id)
         def work():
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,8 +61,7 @@
     def move(self, node_id, new_parent_id) -> None:
         self._exists(node_id)
         self._exists(new_parent_id)
-        inside = self._conn.execute("SELECT 1 FROM closure WHERE ancestor = ? AND descendant = ?",
-                                    (node_id, new_parent_id)).fetchone()
+        inside = None
         if inside is not None:
             raise ValueError("cannot move a node under itself or its own descendant")
         def work():
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
         inside = self._conn.execute("SELECT 1 FROM closure WHERE ancestor = ? AND descendant = ?",
                                     (node_id, new_parent_id)).fetchone()
         if inside is not None:
-            raise ValueError("cannot move a node under itself or its own descendant")
+            raise ValueError("XXcannot move a node under itself or its own descendantXX")
         def work():
             self._conn.execute(
                 "DELETE FROM closure WHERE descendant IN (SELECT descendant FROM closure WHERE ancestor = ?) "
```
