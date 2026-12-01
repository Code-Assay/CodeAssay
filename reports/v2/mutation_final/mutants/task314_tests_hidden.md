# task314 / tests_hidden: 4 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 def _check(msg: str) -> None:
     if not isinstance(msg, str):
-        raise TypeError("msg must be str")
+        raise TypeError("XXmsg must be strXX")
 
 
 class ListLogger(Logger):
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
         self._log("info", msg)
 
     def warn(self, msg: str) -> None:
-        self._log("warn", msg)
+        self._log("XXwarnXX", msg)
 
     def error(self, msg: str) -> None:
         self._log("error", msg)
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         self._log("warn", msg)
 
     def error(self, msg: str) -> None:
-        self._log("error", msg)
+        self._log("XXerrorXX", msg)
 
     @property
     def entries(self) -> list[tuple[str, str]]:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
 class Service:
     def __init__(self, logger: Logger) -> None:
         if not isinstance(logger, Logger):
-            raise TypeError("logger must be a Logger")
+            raise TypeError("XXlogger must be a LoggerXX")
         self.logger = logger
 
     def run(self, x: int) -> int:
```
