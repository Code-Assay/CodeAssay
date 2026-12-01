# task228 / tests_hidden: 2 surviving mutants

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
 def _check_name(name):
     if not isinstance(name, str) or name == "":
-        raise ValueError("name must be a non-empty string")
+        raise ValueError("XXname must be a non-empty stringXX")
 
 
 class TagStore:
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
         try:
             cur = self._conn.execute("INSERT INTO items (name) VALUES (?)", (name,))
         except sqlite3.IntegrityError:
-            raise ValueError(f"item already exists: {name!r}") from None
+            raise ValueError(f"XXitem already exists: {name!r}XX") from None
         self._conn.commit()
         return cur.lastrowid
```
