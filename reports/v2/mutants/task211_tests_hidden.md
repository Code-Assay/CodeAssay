# task211 / tests_hidden: 11 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
     def __init__(self) -> None:
         self._fields: list[tuple[str, list[tuple[str, Any]]]] = []
-        self._rules: list[tuple[str, Any]] | None = None
+        self._rules: list[tuple[str, Any]] & None = None
 
     def field(self, name: str) -> "Validator":
         if not isinstance(name, str) or not name:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         self._rules: list[tuple[str, Any]] | None = None
 
     def field(self, name: str) -> "Validator":
-        if not isinstance(name, str) or not name:
+        if not isinstance(name, str) and not name:
             raise ValueError("field name must be a non-empty str")
         self._rules = []
         self._fields.append((name, self._rules))
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
     def field(self, name: str) -> "Validator":
         if not isinstance(name, str) or not name:
-            raise ValueError("field name must be a non-empty str")
+            raise ValueError("XXfield name must be a non-empty strXX")
         self._rules = []
         self._fields.append((name, self._rules))
         return self
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
     def _add(self, kind: str, arg: Any) -> "Validator":
         if self._rules is None:
-            raise RuntimeError("call field() before adding rules")
+            raise RuntimeError("XXcall field() before adding rulesXX")
         self._rules.append((kind, arg))
         return self
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         return self._add("matches", (pattern, re.compile(pattern)))
 
     def custom(self, fn: Callable[[Any], bool], message: str) -> "Validator":
-        return self._add("custom", (fn, message))
+        return self._add("XXcustomXX", (fn, message))
 
     @staticmethod
     def _fails(kind: str, arg: Any, value: Any, name: str) -> str | None:
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
             pattern, compiled = arg
             if not isinstance(value, str) or compiled.fullmatch(value) is None:
                 return f"{name} must match {pattern}"
-        elif kind == "custom":
+        elif kind == "XXcustomXX":
             fn, message = arg
             if not fn(value):
                 return message
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
             if not isinstance(value, str) or compiled.fullmatch(value) is None:
                 return f"{name} must match {pattern}"
         elif kind == "custom":
-            fn, message = arg
+            fn, message = None
             if not fn(value):
                 return message
         return None
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
                 return f"{name} must match {pattern}"
         elif kind == "custom":
             fn, message = arg
-            if not fn(value):
+            if  fn(value):
                 return message
         return None
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
 
     def validate(self, data: dict) -> list[str]:
         if not isinstance(data, dict):
-            raise TypeError("data must be a dict")
+            raise TypeError("XXdata must be a dictXX")
         messages: list[str] = []
         for name, rules in self._fields:
             if name not in data:
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
                     messages.append(f"{name} is required")
                 continue
             for kind, arg in rules:
-                if kind == "required":
+                if kind == "XXrequiredXX":
                     continue
                 msg = self._fails(kind, arg, data[name], name)
                 if msg is not None:
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,6 +75,6 @@
                 msg = self._fails(kind, arg, data[name], name)
                 if msg is not None:
                     messages.append(msg)
-                    break
+                    continue
         return messages
```
