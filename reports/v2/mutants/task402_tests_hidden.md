# task402 / tests_hidden: 10 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 class JsonLogWriter:
     def __init__(self, path: str, max_lines: int, backups: int):
-        for name, value, low in (("max_lines", max_lines, 1), ("backups", backups, 0)):
+        for name, value, low in (("XXmax_linesXX", max_lines, 1), ("backups", backups, 0)):
             if isinstance(value, bool) or not isinstance(value, int) or value < low:
                 raise ValueError(f"{name} must be an int >= {low}")
         self.path = path
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 class JsonLogWriter:
     def __init__(self, path: str, max_lines: int, backups: int):
-        for name, value, low in (("max_lines", max_lines, 1), ("backups", backups, 0)):
+        for name, value, low in (("max_lines", max_lines, 1), ("XXbackupsXX", backups, 0)):
             if isinstance(value, bool) or not isinstance(value, int) or value < low:
                 raise ValueError(f"{name} must be an int >= {low}")
         self.path = path
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 class JsonLogWriter:
     def __init__(self, path: str, max_lines: int, backups: int):
-        for name, value, low in (("max_lines", max_lines, 1), ("backups", backups, 0)):
+        for name, value, low in (("max_lines", max_lines, 1), ("backups", backups, 1)):
             if isinstance(value, bool) or not isinstance(value, int) or value < low:
                 raise ValueError(f"{name} must be an int >= {low}")
         self.path = path
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 class JsonLogWriter:
     def __init__(self, path: str, max_lines: int, backups: int):
         for name, value, low in (("max_lines", max_lines, 1), ("backups", backups, 0)):
-            if isinstance(value, bool) or not isinstance(value, int) or value < low:
+            if isinstance(value, bool) and not isinstance(value, int) or value < low:
                 raise ValueError(f"{name} must be an int >= {low}")
         self.path = path
         self.max_lines = max_lines
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     def __init__(self, path: str, max_lines: int, backups: int):
         for name, value, low in (("max_lines", max_lines, 1), ("backups", backups, 0)):
             if isinstance(value, bool) or not isinstance(value, int) or value < low:
-                raise ValueError(f"{name} must be an int >= {low}")
+                raise ValueError(f"XX{name} must be an int >= {low}XX")
         self.path = path
         self.max_lines = max_lines
         self.backups = backups
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
             last = self._backup(self.backups)
             if os.path.exists(last):
                 os.remove(last)
-            for k in range(self.backups - 1, 0, -1):
+            for k in range(self.backups + 1, 0, -1):
                 if os.path.exists(self._backup(k)):
                     os.replace(self._backup(k), self._backup(k + 1))
             os.replace(self.path, self._backup(1))
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
     def write(self, record: dict, now: int) -> None:
         if not isinstance(record, dict):
-            raise TypeError("record must be a dict")
+            raise TypeError("XXrecord must be a dictXX")
         payload = dict(record)
         payload["ts"] = now
         try:
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         payload = dict(record)
         payload["ts"] = now
         try:
-            line = json.dumps(payload, sort_keys=True)
+            line = json.dumps(payload, sort_keys=False)
         except ValueError as exc:
             raise TypeError(f"record cannot be serialized: {exc}") from None
         with open(self.path, "a", encoding="utf-8") as fh:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
         try:
             line = json.dumps(payload, sort_keys=True)
         except ValueError as exc:
-            raise TypeError(f"record cannot be serialized: {exc}") from None
+            raise TypeError(f"XXrecord cannot be serialized: {exc}XX") from None
         with open(self.path, "a", encoding="utf-8") as fh:
             fh.write(line + "\n")
         self._lines += 1
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
                 try:
                     records.append(json.loads(line))
                 except ValueError:
-                    raise ValueError(f"invalid JSON line in {path}") from None
+                    raise ValueError(f"XXinvalid JSON line in {path}XX") from None
         return records
 
     def read_all(self) -> list:
```
