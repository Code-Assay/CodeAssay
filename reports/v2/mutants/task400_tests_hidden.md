# task400 / tests_hidden: 8 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 def _forget_subtree(path: tuple, sources: dict) -> None:
     """Drop the origins recorded below path, which a replacement makes obsolete."""
-    for key in [k for k in sources if len(k) > len(path) and k[:len(path)] == path]:
+    for key in [k for k in sources if len(k) >= len(path) and k[:len(path)] == path]:
         del sources[key]
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
 def _build(paths: list, env: dict, env_prefix: str) -> tuple:
     if not isinstance(env_prefix, str):
-        raise TypeError("env_prefix must be a str")
+        raise TypeError("XXenv_prefix must be a strXX")
     config: dict = {}
     sources: dict = {}
     for path in paths:
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     sources: dict = {}
     for path in paths:
         if not os.path.exists(path):
-            continue
+            break
         with open(path, "r", encoding="utf-8") as fh:
             try:
                 data = json.load(fh)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
             try:
                 data = json.load(fh)
             except ValueError as exc:
-                raise ValueError(f"invalid JSON in {path}: {exc}") from None
+                raise ValueError(f"XXinvalid JSON in {path}: {exc}XX") from None
         if not isinstance(data, dict):
             raise ValueError(f"top-level value in {path} is not an object")
         _deep_merge(config, data, f"file:{path}", (), sources)
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
             except ValueError as exc:
                 raise ValueError(f"invalid JSON in {path}: {exc}") from None
         if not isinstance(data, dict):
-            raise ValueError(f"top-level value in {path} is not an object")
+            raise ValueError(f"XXtop-level value in {path} is not an objectXX")
         _deep_merge(config, data, f"file:{path}", (), sources)
     for name in sorted(env):
         if not name.startswith(env_prefix):
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
         _deep_merge(config, data, f"file:{path}", (), sources)
     for name in sorted(env):
         if not name.startswith(env_prefix):
-            continue
+            break
         keys = name[len(env_prefix):].lower().split("__")
         node = config
         for key in keys[:-1]:
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
         node = config
         for key in keys[:-1]:
             if not isinstance(node.get(key), dict):
-                node[key] = {}
+                node[key] = None
             node = node[key]
         value = _parse_env(env[name])
         _forget_subtree(tuple(keys), sources)
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,5 +75,5 @@
 
 def explain(paths: list, env: dict, key_path: str, env_prefix: str = "APP_") -> str:
     sources = _build(paths, env, env_prefix)[1]
-    return sources.get(tuple(key_path.split(".")), "unset")
+    return sources.get(tuple(key_path.split(".")), "XXunsetXX")
```
