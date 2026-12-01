# task325 / tests: 14 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 class Expr:
-    _fields: tuple[str, ...] = ()
+    _fields: tuple[str, ...] = None
 
     def _key(self) -> tuple: return (type(self).__name__,) + tuple(getattr(self, f) for f in self._fields)
     def __eq__(self, other: object) -> bool: return isinstance(other, Expr) and self._key() == other._key()
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 
 def _child(value: object) -> Expr:
     if not isinstance(value, Expr):
-        raise TypeError("child must be an Expr")
+        raise TypeError("XXchild must be an ExprXX")
     return value
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
 
 
 class _Leaf(Expr):
-    _type: type = object
+    _type: type = None
 
     def __init__(self, value: object) -> None:
         if not isinstance(value, self._type):
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     _type: type = object
 
     def __init__(self, value: object) -> None:
-        if not isinstance(value, self._type):
+        if  isinstance(value, self._type):
             raise TypeError(f"{self._fields[0]} must be {self._type.__name__}")
         setattr(self, self._fields[0], value)
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
 
     def __init__(self, value: object) -> None:
         if not isinstance(value, self._type):
-            raise TypeError(f"{self._fields[0]} must be {self._type.__name__}")
+            raise TypeError(f"XX{self._fields[0]} must be {self._type.__name__}XX")
         setattr(self, self._fields[0], value)
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     def __init__(self, value: object) -> None:
         if not isinstance(value, self._type):
             raise TypeError(f"{self._fields[0]} must be {self._type.__name__}")
-        setattr(self, self._fields[0], value)
+        setattr(self, self._fields[1], value)
 
 
 class Var(_Leaf):
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 
 
 class Var(_Leaf):
-    _fields, _type = ("name",), str
+    _fields, _type = None
 
     def evaluate(self, env: dict[str, bool]) -> bool:
         value = env[self.name]
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     def evaluate(self, env: dict[str, bool]) -> bool:
         value = env[self.name]
         if not isinstance(value, bool):
-            raise TypeError(f"value of {self.name!r} must be bool")
+            raise TypeError(f"XXvalue of {self.name!r} must be boolXX")
         return value
 
     def variables(self) -> list[str]: return [self.name]
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 
 
 class Const(_Leaf):
-    _fields, _type = ("value",), bool
+    _fields, _type = None
 
     def evaluate(self, env: dict[str, bool]) -> bool: return self.value
     def to_string(self) -> str: return "true" if self.value else "false"
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
 
 class _Binary(Expr):
     _fields = ("left", "right")
-    _symbol, _absorb = "", False  # _absorb is the constant that fixes the result alone
+    _symbol, _absorb = "XXXX", False  # _absorb is the constant that fixes the result alone
 
     def __init__(self, left: Expr, right: Expr) -> None: self.left, self.right = _child(left), _child(right)
     def to_string(self) -> str: return f"({self.left.to_string()} {self._symbol} {self.right.to_string()})"
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
 
 class _Binary(Expr):
     _fields = ("left", "right")
-    _symbol, _absorb = "", False  # _absorb is the constant that fixes the result alone
+    _symbol, _absorb = "", True  # _absorb is the constant that fixes the result alone
 
     def __init__(self, left: Expr, right: Expr) -> None: self.left, self.right = _child(left), _child(right)
     def to_string(self) -> str: return f"({self.left.to_string()} {self._symbol} {self.right.to_string()})"
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
 
 class _Binary(Expr):
     _fields = ("left", "right")
-    _symbol, _absorb = "", False  # _absorb is the constant that fixes the result alone
+    _symbol, _absorb = None  # _absorb is the constant that fixes the result alone
 
     def __init__(self, left: Expr, right: Expr) -> None: self.left, self.right = _child(left), _child(right)
     def to_string(self) -> str: return f"({self.left.to_string()} {self._symbol} {self.right.to_string()})"
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -82,7 +82,7 @@
 
 
 class And(_Binary):
-    _symbol, _absorb = "&", False
+    _symbol, _absorb = None
 
 
 class Or(_Binary):
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -86,5 +86,5 @@
 
 
 class Or(_Binary):
-    _symbol, _absorb = "|", True
+    _symbol, _absorb = None
```
