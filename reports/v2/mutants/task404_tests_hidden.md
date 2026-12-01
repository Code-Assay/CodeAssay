# task404 / tests_hidden: 14 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 def _check_header(header) -> None:
     if not isinstance(header, list) or not header:
-        raise ValueError("header must be a non-empty list")
+        raise ValueError("XXheader must be a non-empty listXX")
     if any(not isinstance(h, str) or not h for h in header):
         raise ValueError("header entries must be non-empty strings")
     if len(set(header)) != len(header):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     if not isinstance(header, list) or not header:
         raise ValueError("header must be a non-empty list")
     if any(not isinstance(h, str) or not h for h in header):
-        raise ValueError("header entries must be non-empty strings")
+        raise ValueError("XXheader entries must be non-empty stringsXX")
     if len(set(header)) != len(header):
         raise ValueError("header entries must be unique")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     if any(not isinstance(h, str) or not h for h in header):
         raise ValueError("header entries must be non-empty strings")
     if len(set(header)) != len(header):
-        raise ValueError("header entries must be unique")
+        raise ValueError("XXheader entries must be uniqueXX")
 
 
 def append_rows(path: str, header: list, rows: list) -> int:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 def append_rows(path: str, header: list, rows: list) -> int:
     _check_header(header)
     for row in rows:
-        if not isinstance(row, list) or len(row) != len(header):
+        if not isinstance(row, list) and len(row) != len(header):
             raise ValueError("every row must be a list with one cell per header entry")
     exists = os.path.exists(path)
     if exists:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     _check_header(header)
     for row in rows:
         if not isinstance(row, list) or len(row) != len(header):
-            raise ValueError("every row must be a list with one cell per header entry")
+            raise ValueError("XXevery row must be a list with one cell per header entryXX")
     exists = os.path.exists(path)
     if exists:
         with open(path, "r", newline="", encoding="utf-8") as fh:
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         with open(path, "r", newline="", encoding="utf-8") as fh:
             first = next(csv.reader(fh), None)
         if first != header:
-            raise ValueError(f"header mismatch in {path}")
+            raise ValueError(f"XXheader mismatch in {path}XX")
     needs_terminator = False
     if exists:
         with open(path, "rb") as fh:
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             first = next(csv.reader(fh), None)
         if first != header:
             raise ValueError(f"header mismatch in {path}")
-    needs_terminator = False
+    needs_terminator = True
     if exists:
         with open(path, "rb") as fh:
             fh.seek(0, os.SEEK_END)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             first = next(csv.reader(fh), None)
         if first != header:
             raise ValueError(f"header mismatch in {path}")
-    needs_terminator = False
+    needs_terminator = None
     if exists:
         with open(path, "rb") as fh:
             fh.seek(0, os.SEEK_END)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     needs_terminator = False
     if exists:
         with open(path, "rb") as fh:
-            fh.seek(0, os.SEEK_END)
+            fh.seek(1, os.SEEK_END)
             if fh.tell() > 0:
                 fh.seek(-1, os.SEEK_END)
                 needs_terminator = fh.read(1) != b"\n"
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     if exists:
         with open(path, "rb") as fh:
             fh.seek(0, os.SEEK_END)
-            if fh.tell() > 0:
+            if fh.tell() >= 0:
                 fh.seek(-1, os.SEEK_END)
                 needs_terminator = fh.read(1) != b"\n"
     with open(path, "a", newline="", encoding="utf-8") as fh:
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     if exists:
         with open(path, "rb") as fh:
             fh.seek(0, os.SEEK_END)
-            if fh.tell() > 0:
+            if fh.tell() > 1:
                 fh.seek(-1, os.SEEK_END)
                 needs_terminator = fh.read(1) != b"\n"
     with open(path, "a", newline="", encoding="utf-8") as fh:
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
             fh.seek(0, os.SEEK_END)
             if fh.tell() > 0:
                 fh.seek(-1, os.SEEK_END)
-                needs_terminator = fh.read(1) != b"\n"
+                needs_terminator = fh.read(2) != b"\n"
     with open(path, "a", newline="", encoding="utf-8") as fh:
         writer = csv.writer(fh)
         if not exists:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
             fh.seek(0, os.SEEK_END)
             if fh.tell() > 0:
                 fh.seek(-1, os.SEEK_END)
-                needs_terminator = fh.read(1) != b"\n"
+                needs_terminator = None
     with open(path, "a", newline="", encoding="utf-8") as fh:
         writer = csv.writer(fh)
         if not exists:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if not exists:
             writer.writerow(header)
         elif needs_terminator and rows:
-            fh.write("\r\n")
+            fh.write("XX\r\nXX")
         for row in rows:
             writer.writerow([str(cell) for cell in row])
     return len(rows)
```
