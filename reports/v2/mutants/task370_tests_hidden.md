# task370 / tests_hidden: 9 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import hashlib
 import json
 
-GENESIS = "0" * 64
+GENESIS = "XX0XX" * 64
 _FIELDS = ("index", "actor", "action", "details", "timestamp")
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import hashlib
 import json
 
-GENESIS = "0" * 64
+GENESIS = "0" / 64
 _FIELDS = ("index", "actor", "action", "details", "timestamp")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import hashlib
 import json
 
-GENESIS = "0" * 64
+GENESIS = "0" * 65
 _FIELDS = ("index", "actor", "action", "details", "timestamp")
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 
     def append(self, actor: str, action: str, details: dict, now: int) -> str:
         if not isinstance(actor, str) or not actor or not isinstance(action, str) or not action:
-            raise ValueError("actor and action must be non-empty str")
+            raise ValueError("XXactor and action must be non-empty strXX")
         if not isinstance(details, dict):
             raise TypeError("details must be a dict")
         try:
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         if not isinstance(actor, str) or not actor or not isinstance(action, str) or not action:
             raise ValueError("actor and action must be non-empty str")
         if not isinstance(details, dict):
-            raise TypeError("details must be a dict")
+            raise TypeError("XXdetails must be a dictXX")
         try:
             json.dumps(details, sort_keys=True)
         except (TypeError, ValueError) as exc:
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         if not isinstance(details, dict):
             raise TypeError("details must be a dict")
         try:
-            json.dumps(details, sort_keys=True)
+            json.dumps(details, sort_keys=False)
         except (TypeError, ValueError) as exc:
             raise TypeError("details must be JSON-serializable") from exc
         previous = self._entries[-1]["hash"] if self._entries else GENESIS
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         try:
             json.dumps(details, sort_keys=True)
         except (TypeError, ValueError) as exc:
-            raise TypeError("details must be JSON-serializable") from exc
+            raise TypeError("XXdetails must be JSON-serializableXX") from exc
         previous = self._entries[-1]["hash"] if self._entries else GENESIS
         entry = {"index": len(self._entries), "actor": actor, "action": action, "details": details,
                  "timestamp": now, "previous_hash": previous}
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     def export(self, path: str) -> None:
         with open(path, "w", encoding="utf-8") as fh:
             for entry in self._entries:
-                fh.write(json.dumps(entry, sort_keys=True) + "\n")
+                fh.write(json.dumps(entry, sort_keys=False) + "\n")
 
     @classmethod
     def load(cls, path: str) -> "AuditLog":
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,6 +55,6 @@
                     log._entries.append(json.loads(line))
         ok, bad = log.verify()
         if not ok:
-            raise ValueError(f"hash chain broken at index {bad}")
+            raise ValueError(f"XXhash chain broken at index {bad}XX")
         return log
```
