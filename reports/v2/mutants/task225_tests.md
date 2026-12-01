# task225 / tests: 7 surviving mutants

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             return
         with open(path, "r", encoding="utf-8") as fh:
             for number, line in enumerate(fh, start=1):
-                self._lines += 1
+                self._lines = 1
                 try:
                     record = json.loads(line)
                 except ValueError:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             return
         with open(path, "r", encoding="utf-8") as fh:
             for number, line in enumerate(fh, start=1):
-                self._lines += 1
+                self._lines -= 1
                 try:
                     record = json.loads(line)
                 except ValueError:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             return
         with open(path, "r", encoding="utf-8") as fh:
             for number, line in enumerate(fh, start=1):
-                self._lines += 1
+                self._lines += 2
                 try:
                     record = json.loads(line)
                 except ValueError:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
                 try:
                     record = json.loads(line)
                 except ValueError:
-                    raise ValueError(f"corrupt record at line {number}") from None
+                    raise ValueError(f"XXcorrupt record at line {number}XX") from None
                 if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
                     raise ValueError(f"corrupt record at line {number}")
                 if "key" not in record or (record["op"] == "set" and "value" not in record):
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
                 except ValueError:
                     raise ValueError(f"corrupt record at line {number}") from None
                 if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
-                    raise ValueError(f"corrupt record at line {number}")
+                    raise ValueError(f"XXcorrupt record at line {number}XX")
                 if "key" not in record or (record["op"] == "set" and "value" not in record):
                     raise ValueError(f"corrupt record at line {number}")
                 if record["op"] == "set":
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
                 if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
                     raise ValueError(f"corrupt record at line {number}")
                 if "key" not in record or (record["op"] == "set" and "value" not in record):
-                    raise ValueError(f"corrupt record at line {number}")
+                    raise ValueError(f"XXcorrupt record at line {number}XX")
                 if record["op"] == "set":
                     self._index[record["key"]] = record["value"]
                 else:
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
 
     def compact(self):
         before = self._lines
-        tmp = self._path + ".tmp"
+        tmp = self._path + "XX.tmpXX"
         with open(tmp, "w", encoding="utf-8") as fh:
             for key in sorted(self._index):
                 fh.write(json.dumps({"op": "set", "key": key, "value": self._index[key]}) + "\n")
```
