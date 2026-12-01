# task397 / tests_hidden: 7 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
     @staticmethod
     def _check(name) -> None:
         if not isinstance(name, str) or not name:
-            raise ValueError("lock name must be a non-empty str")
+            raise ValueError("XXlock name must be a non-empty strXX")
 
     def acquire(self, name: str) -> None:
         self._check(name)
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         with self._lock:
             held = self._held.setdefault(tid, [])
             if name in held:
-                raise RuntimeError(f"{name!r} is already held by this thread")
+                raise RuntimeError(f"XX{name!r} is already held by this threadXX")
             for other in held:
                 self._edges.setdefault(other, set()).add(name)
             self._edges.setdefault(name, set())
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         with self._lock:
             held = self._held.get(tid, [])
             if name not in held:
-                raise RuntimeError(f"{name!r} is not held by this thread")
+                raise RuntimeError(f"XX{name!r} is not held by this threadXX")
             held.remove(name)
 
     def _reachable(self, start: str) -> set:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         tid = threading.get_ident()
         with self._lock:
             held = self._held.get(tid, [])
-            if not held or name not in self._edges:
+            if not held and name not in self._edges:
                 return False
             return bool(self._reachable(name) & set(held))
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
                     if nxt == start:
                         smallest = path.index(min(path))
                         found.add(tuple(path[smallest:] + path[:smallest]))
-                    elif nxt not in seen and nxt > start:
+                    elif nxt not in seen and nxt >= start:
                         walk(start, nxt, path + [nxt], seen | {nxt})
 
             for name in sorted(self._edges):
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
                     if nxt == start:
                         smallest = path.index(min(path))
                         found.add(tuple(path[smallest:] + path[:smallest]))
-                    elif nxt not in seen and nxt > start:
+                    elif nxt not in seen or nxt > start:
                         walk(start, nxt, path + [nxt], seen | {nxt})
 
             for name in sorted(self._edges):
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
                         smallest = path.index(min(path))
                         found.add(tuple(path[smallest:] + path[:smallest]))
                     elif nxt not in seen and nxt > start:
-                        walk(start, nxt, path + [nxt], seen | {nxt})
+                        walk(start, nxt, path + [nxt], seen & {nxt})
 
             for name in sorted(self._edges):
                 walk(name, name, [name], {name})
```
