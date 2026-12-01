# task352 / tests_hidden: 13 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 def _strip_strings(sql: str) -> str:
     out, quoted = [], False
     for ch in sql:
-        if ch == "'":
+        if ch == "XX'XX":
             quoted = not quoted
             continue
         if not quoted:
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     out, quoted = [], False
     for ch in sql:
         if ch == "'":
-            quoted = not quoted
+            quoted =  quoted
             continue
         if not quoted:
             out.append(ch)
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     out, quoted = [], False
     for ch in sql:
         if ch == "'":
-            quoted = not quoted
+            quoted = None
             continue
         if not quoted:
             out.append(ch)
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     for ch in sql:
         if ch == "'":
             quoted = not quoted
-            continue
+            break
         if not quoted:
             out.append(ch)
     return "".join(out)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 def _check_sql(sql: str) -> str:
     if not isinstance(sql, str):
-        raise TypeError("sql must be a str")
+        raise TypeError("XXsql must be a strXX")
     text = sql.strip()
     if not text.upper().startswith("SELECT"):
         raise ValueError("sql must be a SELECT statement")
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         raise TypeError("sql must be a str")
     text = sql.strip()
     if not text.upper().startswith("SELECT"):
-        raise ValueError("sql must be a SELECT statement")
+        raise ValueError("XXsql must be a SELECT statementXX")
     if ";" in text:
         raise ValueError("sql must not contain a semicolon")
     if _WORD.search(_strip_strings(text)):
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     if not text.upper().startswith("SELECT"):
         raise ValueError("sql must be a SELECT statement")
     if ";" in text:
-        raise ValueError("sql must not contain a semicolon")
+        raise ValueError("XXsql must not contain a semicolonXX")
     if _WORD.search(_strip_strings(text)):
         raise ValueError("sql must not contain LIMIT or OFFSET")
     return text
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     if ";" in text:
         raise ValueError("sql must not contain a semicolon")
     if _WORD.search(_strip_strings(text)):
-        raise ValueError("sql must not contain LIMIT or OFFSET")
+        raise ValueError("XXsql must not contain LIMIT or OFFSETXX")
     return text
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 
 def paginate(conn, sql: str, params: tuple = (), page: int = 1, per_page: int = 10) -> dict:
     text = _check_sql(sql)
-    for value, name in ((page, "page"), (per_page, "per_page")):
+    for value, name in ((page, "XXpageXX"), (per_page, "per_page")):
         if isinstance(value, bool) or not isinstance(value, int) or value < 1:
             raise ValueError(f"{name} must be an int >= 1")
     params = tuple(params)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 
 def paginate(conn, sql: str, params: tuple = (), page: int = 1, per_page: int = 10) -> dict:
     text = _check_sql(sql)
-    for value, name in ((page, "page"), (per_page, "per_page")):
+    for value, name in ((page, "page"), (per_page, "XXper_pageXX")):
         if isinstance(value, bool) or not isinstance(value, int) or value < 1:
             raise ValueError(f"{name} must be an int >= 1")
     params = tuple(params)
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 def paginate(conn, sql: str, params: tuple = (), page: int = 1, per_page: int = 10) -> dict:
     text = _check_sql(sql)
     for value, name in ((page, "page"), (per_page, "per_page")):
-        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
+        if isinstance(value, bool) and not isinstance(value, int) or value < 1:
             raise ValueError(f"{name} must be an int >= 1")
     params = tuple(params)
     total = conn.execute(f"SELECT COUNT(*) FROM ({text}) AS sub", params).fetchone()[0]
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     text = _check_sql(sql)
     for value, name in ((page, "page"), (per_page, "per_page")):
         if isinstance(value, bool) or not isinstance(value, int) or value < 1:
-            raise ValueError(f"{name} must be an int >= 1")
+            raise ValueError(f"XX{name} must be an int >= 1XX")
     params = tuple(params)
     total = conn.execute(f"SELECT COUNT(*) FROM ({text}) AS sub", params).fetchone()[0]
     pages = max(1, math.ceil(total / per_page))
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,5 +40,5 @@
     names = [d[0] for d in cursor.description]
     items = [dict(zip(names, row)) for row in cursor.fetchall()]
     return {"items": items, "page": page, "per_page": per_page, "total": total, "pages": pages,
-            "has_next": page < pages, "has_prev": page > 1}
+            "has_next": page < pages, "has_prev": page > 2}
```
