# task344 / tests_hidden: 20 surviving mutants

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def _ident(name):
     if not isinstance(name, str) or not _IDENT_RE.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return '"' + name + '"'
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 
 def _count(n, label):
-    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
+    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
         raise ValueError(f"{label} must be a non-negative int")
     return n
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 
 def _count(n, label):
-    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
+    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
         raise ValueError(f"{label} must be a non-negative int")
     return n
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 
 def _count(n, label):
-    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
+    if isinstance(n, bool) and not isinstance(n, int) or n < 0:
         raise ValueError(f"{label} must be a non-negative int")
     return n
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 def _count(n, label):
     if isinstance(n, bool) or not isinstance(n, int) or n < 0:
-        raise ValueError(f"{label} must be a non-negative int")
+        raise ValueError(f"XX{label} must be a non-negative intXX")
     return n
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         self._table = _ident(table)
         self._cols = tuple(cols)
         self._where = tuple(where)
-        self._order = order
+        self._order = None
         self._limit = limit
         self._offset = offset
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         self._cols = tuple(cols)
         self._where = tuple(where)
         self._order = order
-        self._limit = limit
+        self._limit = None
         self._offset = offset
 
     def _copy(self, **changes):
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         self._where = tuple(where)
         self._order = order
         self._limit = limit
-        self._offset = offset
+        self._offset = None
 
     def _copy(self, **changes):
         state = {"cols": self._cols, "where": self._where, "order": self._order,
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     def where(self, column, op, value):
         col = _ident(column)
         if op not in _OPS:
-            raise ValueError(f"unsupported operator: {op!r}")
+            raise ValueError(f"XXunsupported operator: {op!r}XX")
         if op == "IN":
             if not isinstance(value, (list, tuple)) or len(value) == 0:
                 raise ValueError("IN requires a non-empty list or tuple")
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
         if op not in _OPS:
             raise ValueError(f"unsupported operator: {op!r}")
         if op == "IN":
-            if not isinstance(value, (list, tuple)) or len(value) == 0:
+            if not isinstance(value, (list, tuple)) and len(value) == 0:
                 raise ValueError("IN requires a non-empty list or tuple")
             clause = f"{col} IN ({', '.join('?' for _ in value)})"
             params = tuple(value)
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
             raise ValueError(f"unsupported operator: {op!r}")
         if op == "IN":
             if not isinstance(value, (list, tuple)) or len(value) == 0:
-                raise ValueError("IN requires a non-empty list or tuple")
+                raise ValueError("XXIN requires a non-empty list or tupleXX")
             clause = f"{col} IN ({', '.join('?' for _ in value)})"
             params = tuple(value)
         else:
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
 
     def order_by(self, column, direction="asc"):
         col = _ident(column)
-        if not isinstance(direction, str) or direction.upper() not in ("ASC", "DESC"):
+        if not isinstance(direction, str) and direction.upper() not in ("ASC", "DESC"):
             raise ValueError("direction must be asc or desc")
         return self._copy(order=(col, direction.upper()))
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
     def order_by(self, column, direction="asc"):
         col = _ident(column)
         if not isinstance(direction, str) or direction.upper() not in ("ASC", "DESC"):
-            raise ValueError("direction must be asc or desc")
+            raise ValueError("XXdirection must be asc or descXX")
         return self._copy(order=(col, direction.upper()))
 
     def limit(self, n):
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         return self._copy(order=(col, direction.upper()))
 
     def limit(self, n):
-        return self._copy(limit=_count(n, "limit"))
+        return self._copy(limit=_count(n, "XXlimitXX"))
 
     def offset(self, n):
         return self._copy(offset=_count(n, "offset"))
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
         return self._copy(limit=_count(n, "limit"))
 
     def offset(self, n):
-        return self._copy(offset=_count(n, "offset"))
+        return self._copy(offset=_count(n, "XXoffsetXX"))
 
     def build(self):
         if self._offset is not None and self._limit is None:
```

## mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
         return self._copy(offset=_count(n, "offset"))
 
     def build(self):
-        if self._offset is not None and self._limit is None:
+        if self._offset is not None and self._limit is not None:
             raise ValueError("offset requires a limit")
         sql = f"SELECT {', '.join(self._cols) or '*'} FROM {self._table}"
         params = []
```

## mutant 78
```diff
--- src/solution.py
+++ src/solution.py
@@ -66,7 +66,7 @@
 
     def build(self):
         if self._offset is not None and self._limit is None:
-            raise ValueError("offset requires a limit")
+            raise ValueError("XXoffset requires a limitXX")
         sql = f"SELECT {', '.join(self._cols) or '*'} FROM {self._table}"
         params = []
         if self._where:
```

## mutant 101
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,7 +79,7 @@
             sql += " LIMIT ?"
             params.append(self._limit)
         if self._offset is not None:
-            sql += " OFFSET ?"
+            sql = " OFFSET ?"
             params.append(self._offset)
         return sql, tuple(params)
```

## mutant 102
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,7 +79,7 @@
             sql += " LIMIT ?"
             params.append(self._limit)
         if self._offset is not None:
-            sql += " OFFSET ?"
+            sql -= " OFFSET ?"
             params.append(self._offset)
         return sql, tuple(params)
```

## mutant 103
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,7 +79,7 @@
             sql += " LIMIT ?"
             params.append(self._limit)
         if self._offset is not None:
-            sql += " OFFSET ?"
+            sql += "XX OFFSET ?XX"
             params.append(self._offset)
         return sql, tuple(params)
```
