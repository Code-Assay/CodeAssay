# task354 / tests_hidden: 27 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 
 def _check(name) -> str:
-    if not isinstance(name, str) or not _IDENT.match(name):
+    if not isinstance(name, str) and not _IDENT.match(name):
         raise ValueError(f"invalid SQL identifier: {name!r}")
     return name
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _check(name) -> str:
     if not isinstance(name, str) or not _IDENT.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return name
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
 
 def _describe_table(conn, table: str) -> dict:
-    columns = [(r[1], r[2], bool(r[3]), r[4], r[5]) for r in conn.execute(f"PRAGMA table_info({_q(table)})")]
+    columns = [(r[1], r[2], bool(r[4]), r[4], r[5]) for r in conn.execute(f"PRAGMA table_info({_q(table)})")]
     indexes = []
     for row in conn.execute(f"PRAGMA index_list({_q(table)})"):
         name, unique = _check(row[1]), bool(row[2])
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     indexes = []
     for row in conn.execute(f"PRAGMA index_list({_q(table)})"):
         name, unique = _check(row[1]), bool(row[2])
-        cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
+        cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[1])]
         indexes.append((name, unique, cols))
     fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[4], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[3], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[2], r[5]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[1], r[1]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[2]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: None)]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
 def to_markdown(schema: dict) -> str:
     blocks = []
     for table, info in schema.items():
-        lines = [f"## {table}"]
+        lines = [f"XX## {table}XX"]
         for name, type_, notnull, default, pk in info["columns"]:
             line = f"- {name} {type_}"
             if notnull:
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
 def to_markdown(schema: dict) -> str:
     blocks = []
     for table, info in schema.items():
-        lines = [f"## {table}"]
+        lines = None
         for name, type_, notnull, default, pk in info["columns"]:
             line = f"- {name} {type_}"
             if notnull:
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     blocks = []
     for table, info in schema.items():
         lines = [f"## {table}"]
-        for name, type_, notnull, default, pk in info["columns"]:
+        for name, type_, notnull, default, pk in info["XXcolumnsXX"]:
             line = f"- {name} {type_}"
             if notnull:
                 line += " NOT NULL"
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
     for table, info in schema.items():
         lines = [f"## {table}"]
         for name, type_, notnull, default, pk in info["columns"]:
-            line = f"- {name} {type_}"
+            line = f"XX- {name} {type_}XX"
             if notnull:
                 line += " NOT NULL"
             if pk:
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
     for table, info in schema.items():
         lines = [f"## {table}"]
         for name, type_, notnull, default, pk in info["columns"]:
-            line = f"- {name} {type_}"
+            line = None
             if notnull:
                 line += " NOT NULL"
             if pk:
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         for name, type_, notnull, default, pk in info["columns"]:
             line = f"- {name} {type_}"
             if notnull:
-                line += " NOT NULL"
+                line = " NOT NULL"
             if pk:
                 line += " PRIMARY KEY"
             if default is not None:
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         for name, type_, notnull, default, pk in info["columns"]:
             line = f"- {name} {type_}"
             if notnull:
-                line += " NOT NULL"
+                line -= " NOT NULL"
             if pk:
                 line += " PRIMARY KEY"
             if default is not None:
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         for name, type_, notnull, default, pk in info["columns"]:
             line = f"- {name} {type_}"
             if notnull:
-                line += " NOT NULL"
+                line += "XX NOT NULLXX"
             if pk:
                 line += " PRIMARY KEY"
             if default is not None:
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
             if notnull:
                 line += " NOT NULL"
             if pk:
-                line += " PRIMARY KEY"
+                line = " PRIMARY KEY"
             if default is not None:
                 line += f" DEFAULT {default}"
             lines.append(line)
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
             if notnull:
                 line += " NOT NULL"
             if pk:
-                line += " PRIMARY KEY"
+                line -= " PRIMARY KEY"
             if default is not None:
                 line += f" DEFAULT {default}"
             lines.append(line)
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
             if notnull:
                 line += " NOT NULL"
             if pk:
-                line += " PRIMARY KEY"
+                line += "XX PRIMARY KEYXX"
             if default is not None:
                 line += f" DEFAULT {default}"
             lines.append(line)
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
                 line += " NOT NULL"
             if pk:
                 line += " PRIMARY KEY"
-            if default is not None:
+            if default is  None:
                 line += f" DEFAULT {default}"
             lines.append(line)
         blocks.append("\n".join(lines))
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
             if pk:
                 line += " PRIMARY KEY"
             if default is not None:
-                line += f" DEFAULT {default}"
+                line = f" DEFAULT {default}"
             lines.append(line)
         blocks.append("\n".join(lines))
     return "\n\n".join(blocks)
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
             if pk:
                 line += " PRIMARY KEY"
             if default is not None:
-                line += f" DEFAULT {default}"
+                line -= f" DEFAULT {default}"
             lines.append(line)
         blocks.append("\n".join(lines))
     return "\n\n".join(blocks)
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
             if pk:
                 line += " PRIMARY KEY"
             if default is not None:
-                line += f" DEFAULT {default}"
+                line += f"XX DEFAULT {default}XX"
             lines.append(line)
         blocks.append("\n".join(lines))
     return "\n\n".join(blocks)
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,6 +55,6 @@
             if default is not None:
                 line += f" DEFAULT {default}"
             lines.append(line)
-        blocks.append("\n".join(lines))
+        blocks.append("XX\nXX".join(lines))
     return "\n\n".join(blocks)
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,5 +56,5 @@
                 line += f" DEFAULT {default}"
             lines.append(line)
         blocks.append("\n".join(lines))
-    return "\n\n".join(blocks)
+    return "XX\n\nXX".join(blocks)
```
