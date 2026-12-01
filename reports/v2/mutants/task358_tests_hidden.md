# task358 / tests_hidden: 6 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             raise KeyError(node_id)
 
     def _write(self, work):
-        started = not self._conn.in_transaction
+        started =  self._conn.in_transaction
         self._conn.execute("SAVEPOINT tree_write")
         try:
             result = work()
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             raise KeyError(node_id)
 
     def _write(self, work):
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT tree_write")
         try:
             result = work()
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             result = work()
         except Exception:
             self._conn.execute("ROLLBACK TO SAVEPOINT tree_write")
-            self._conn.execute("RELEASE SAVEPOINT tree_write")
+            self._conn.execute("XXRELEASE SAVEPOINT tree_writeXX")
             if started:
                 self._conn.commit()
             raise
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 
     def add(self, name: str, parent_id=None) -> int:
         if not isinstance(name, str) or not name:
-            raise ValueError("name must be a non-empty str")
+            raise ValueError("XXname must be a non-empty strXX")
         if parent_id is not None:
             self._exists(parent_id)
         def work():
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,8 +60,7 @@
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

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
         inside = self._conn.execute("SELECT 1 FROM closure WHERE ancestor = ? AND descendant = ?",
                                     (node_id, new_parent_id)).fetchone()
         if inside is not None:
-            raise ValueError("cannot move a node under itself or its own descendant")
+            raise ValueError("XXcannot move a node under itself or its own descendantXX")
         def work():
             self._conn.execute(
                 "DELETE FROM closure WHERE descendant IN (SELECT descendant FROM closure WHERE ancestor = ?) "
```
