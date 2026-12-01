# task225 / tests_hidden: 16 surviving mutants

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

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
                     record = json.loads(line)
                 except ValueError:
                     raise ValueError(f"corrupt record at line {number}") from None
-                if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
+                if not isinstance(record, dict) or record.get("op") not in ("set", "XXdelXX"):
                     raise ValueError(f"corrupt record at line {number}")
                 if "key" not in record or (record["op"] == "set" and "value" not in record):
                     raise ValueError(f"corrupt record at line {number}")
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

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
                     raise ValueError(f"corrupt record at line {number}") from None
                 if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
                     raise ValueError(f"corrupt record at line {number}")
-                if "key" not in record or (record["op"] == "set" and "value" not in record):
+                if "key" not in record or (record["op"] != "set" and "value" not in record):
                     raise ValueError(f"corrupt record at line {number}")
                 if record["op"] == "set":
                     self._index[record["key"]] = record["value"]
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
                     raise ValueError(f"corrupt record at line {number}") from None
                 if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
                     raise ValueError(f"corrupt record at line {number}")
-                if "key" not in record or (record["op"] == "set" and "value" not in record):
+                if "key" not in record or (record["op"] == "XXsetXX" and "value" not in record):
                     raise ValueError(f"corrupt record at line {number}")
                 if record["op"] == "set":
                     self._index[record["key"]] = record["value"]
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
                     raise ValueError(f"corrupt record at line {number}") from None
                 if not isinstance(record, dict) or record.get("op") not in ("set", "del"):
                     raise ValueError(f"corrupt record at line {number}")
-                if "key" not in record or (record["op"] == "set" and "value" not in record):
+                if "key" not in record and (record["op"] == "set" and "value" not in record):
                     raise ValueError(f"corrupt record at line {number}")
                 if record["op"] == "set":
                     self._index[record["key"]] = record["value"]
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

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 if record["op"] == "set":
                     self._index[record["key"]] = record["value"]
                 else:
-                    self._index.pop(record["key"], None)
+                    self._index.pop(record["XXkeyXX"], None)
 
     def _append(self, record):
         with open(self._path, "a", encoding="utf-8") as fh:
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 
     def delete(self, key):
         if key not in self._index:
-            return False
+            return True
         self._append({"op": "del", "key": key})
         del self._index[key]
         return True
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     def delete(self, key):
         if key not in self._index:
             return False
-        self._append({"op": "del", "key": key})
+        self._append({"XXopXX": "del", "key": key})
         del self._index[key]
         return True
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     def delete(self, key):
         if key not in self._index:
             return False
-        self._append({"op": "del", "key": key})
+        self._append({"op": "XXdelXX", "key": key})
         del self._index[key]
         return True
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     def delete(self, key):
         if key not in self._index:
             return False
-        self._append({"op": "del", "key": key})
+        self._append({"op": "del", "XXkeyXX": key})
         del self._index[key]
         return True
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
 
     def compact(self):
         before = self._lines
-        tmp = self._path + ".tmp"
+        tmp = self._path + "XX.tmpXX"
         with open(tmp, "w", encoding="utf-8") as fh:
             for key in sorted(self._index):
                 fh.write(json.dumps({"op": "set", "key": key, "value": self._index[key]}) + "\n")
```
