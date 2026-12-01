# task351 / tests_hidden: 10 surviving mutants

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
         conn.commit()
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         groups: dict = {}
         for g, total, count in rows:
             old = groups.get(str(g), (0.0, 0))
-            groups[str(g)] = (old[0] + float(total), old[1] + count)
+            groups[str(g)] = (old[1] + float(total), old[1] + count)
         return groups
 
     def rebuild(self) -> int:
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
 
     def record(self, group_key: str, value) -> int:
         if not isinstance(group_key, str):
-            raise ValueError("group_key must be a str")
+            raise ValueError("XXgroup_key must be a strXX")
         if isinstance(value, bool) or not isinstance(value, (int, float)):
             raise TypeError("value must be a number")
         try:
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
     def record(self, group_key: str, value) -> int:
         if not isinstance(group_key, str):
             raise ValueError("group_key must be a str")
-        if isinstance(value, bool) or not isinstance(value, (int, float)):
+        if isinstance(value, bool) and not isinstance(value, (int, float)):
             raise TypeError("value must be a number")
         try:
             self._conn.execute("BEGIN")
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
         if not isinstance(group_key, str):
             raise ValueError("group_key must be a str")
         if isinstance(value, bool) or not isinstance(value, (int, float)):
-            raise TypeError("value must be a number")
+            raise TypeError("XXvalue must be a numberXX")
         try:
             self._conn.execute("BEGIN")
             cur = self._conn.execute(f"INSERT INTO {self._src} ({self._g}, {self._v}) VALUES (?, ?)", (group_key, value))
```

## mutant 75
```diff
--- src/solution.py
+++ src/solution.py
@@ -86,6 +86,6 @@
         stored = {g: (float(t), c) for g, t, c in self._conn.execute(f"SELECT group_key, total, count FROM {self._sum}")}
         fresh = self._aggregate()
         if set(stored) != set(fresh):
-            return False
+            return True
         return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -87,5 +87,5 @@
         fresh = self._aggregate()
         if set(stored) != set(fresh):
             return False
-        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
+        return all(abs(stored[g][0] - fresh[g][0]) < 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
```

## mutant 80
```diff
--- src/solution.py
+++ src/solution.py
@@ -87,5 +87,5 @@
         fresh = self._aggregate()
         if set(stored) != set(fresh):
             return False
-        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
+        return all(abs(stored[g][0] - fresh[g][0]) <= 2e-09 and stored[g][1] == fresh[g][1] for g in fresh)
```

## mutant 84
```diff
--- src/solution.py
+++ src/solution.py
@@ -87,5 +87,5 @@
         fresh = self._aggregate()
         if set(stored) != set(fresh):
             return False
-        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
+        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 or stored[g][1] == fresh[g][1] for g in fresh)
```
