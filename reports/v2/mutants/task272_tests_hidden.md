# task272 / tests_hidden: 10 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 _INT = re.compile(r"[+-]?[0-9]+")
 _FLOAT = re.compile(r"[+-]?([0-9]+\.[0-9]*|\.[0-9]+|[0-9]+)([eE][+-]?[0-9]+)?")
 _DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
-_BOOLS = {"true", "false", "yes", "no"}
+_BOOLS = {"true", "XXfalseXX", "yes", "no"}
 
 
 def _is_date(value: str) -> bool:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 _INT = re.compile(r"[+-]?[0-9]+")
 _FLOAT = re.compile(r"[+-]?([0-9]+\.[0-9]*|\.[0-9]+|[0-9]+)([eE][+-]?[0-9]+)?")
 _DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
-_BOOLS = {"true", "false", "yes", "no"}
+_BOOLS = {"true", "false", "XXyesXX", "no"}
 
 
 def _is_date(value: str) -> bool:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     try:
         datetime.date.fromisoformat(value)
     except ValueError:
-        return False
+        return True
     return True
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
     return "str"
 
 
-def infer_schema(path, sample_rows=None, null_values=("", "NA", "null")):
+def infer_schema(path, sample_rows=None, null_values=("", "NA", "XXnullXX")):
     if sample_rows is not None and sample_rows < 1:
         raise ValueError("sample_rows must be at least 1")
     with open(path, newline="", encoding="utf-8") as fh:
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
 def infer_schema(path, sample_rows=None, null_values=("", "NA", "null")):
     if sample_rows is not None and sample_rows < 1:
-        raise ValueError("sample_rows must be at least 1")
+        raise ValueError("XXsample_rows must be at least 1XX")
     with open(path, newline="", encoding="utf-8") as fh:
         reader = csv.reader(fh)
         header = next(reader, None)
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         reader = csv.reader(fh)
         header = next(reader, None)
         if not header:
-            raise ValueError("file has no header row")
+            raise ValueError("XXfile has no header rowXX")
         if len(set(header)) != len(header):
             raise ValueError("duplicate header names")
         values = [[] for _ in header]
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         if not header:
             raise ValueError("file has no header row")
         if len(set(header)) != len(header):
-            raise ValueError("duplicate header names")
+            raise ValueError("XXduplicate header namesXX")
         values = [[] for _ in header]
         nulls = [0] * len(header)
         examined = 0
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         examined = 0
         for row in reader:
             if not row:
-                continue
+                break
             if sample_rows is not None and examined >= sample_rows:
                 break
             examined += 1
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
             if not row:
                 continue
             if sample_rows is not None and examined >= sample_rows:
-                break
+                continue
             examined += 1
             for i in range(len(header)):
                 if i >= len(row) or row[i] in null_values:
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
                 break
             examined += 1
             for i in range(len(header)):
-                if i >= len(row) or row[i] in null_values:
+                if i > len(row) or row[i] in null_values:
                     nulls[i] += 1
                 else:
                     values[i].append(row[i])
```
