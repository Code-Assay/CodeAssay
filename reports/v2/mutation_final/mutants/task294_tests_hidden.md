# task294 / tests_hidden: 9 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 
 def _point(text: str) -> int:
-    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "big")
+    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:5], "big")
 
 
 class HashRing:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 class HashRing:
     """Consistent hashing with virtual nodes on a 2**32 ring."""
 
-    def __init__(self, replicas: int = 100) -> None:
+    def __init__(self, replicas: int = 101) -> None:
         if isinstance(replicas, bool) or not isinstance(replicas, int) or replicas < 1:
             raise ValueError("replicas must be an int >= 1")
         self._replicas = replicas
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
     """Consistent hashing with virtual nodes on a 2**32 ring."""
 
     def __init__(self, replicas: int = 100) -> None:
-        if isinstance(replicas, bool) or not isinstance(replicas, int) or replicas < 1:
+        if isinstance(replicas, bool) and not isinstance(replicas, int) or replicas < 1:
             raise ValueError("replicas must be an int >= 1")
         self._replicas = replicas
         self._points: list = []       # sorted ring positions
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
     def __init__(self, replicas: int = 100) -> None:
         if isinstance(replicas, bool) or not isinstance(replicas, int) or replicas < 1:
-            raise ValueError("replicas must be an int >= 1")
+            raise ValueError("XXreplicas must be an int >= 1XX")
         self._replicas = replicas
         self._points: list = []       # sorted ring positions
         self._owner: dict = {}        # position -> node
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     @staticmethod
     def _check_node(node) -> None:
         if not isinstance(node, str) or not node:
-            raise ValueError("node must be a non-empty str")
+            raise ValueError("XXnode must be a non-empty strXX")
 
     def add_node(self, node: str) -> None:
         self._check_node(node)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     def add_node(self, node: str) -> None:
         self._check_node(node)
         if node in self._nodes:
-            raise ValueError(f"node {node!r} already present")
+            raise ValueError(f"XXnode {node!r} already presentXX")
         self._nodes.add(node)
         for i in range(self._replicas):
             pos = _point(f"{node}#{i}")
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
             if node not in claimants:
                 claimants.append(node)
             if pos in self._owner:
-                continue  # the earlier node keeps the point
+                break  # the earlier node keeps the point
             self._owner[pos] = node
             bisect.insort(self._points, pos)
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
             if node in claimants:
                 claimants.remove(node)
             if self._owner.get(pos) != node:
-                continue
+                break
             if claimants:
                 self._owner[pos] = claimants[0]  # the point passes to the next node that hashed there
                 continue
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
                 continue
             if claimants:
                 self._owner[pos] = claimants[0]  # the point passes to the next node that hashed there
-                continue
+                break
             del self._owner[pos]
             del self._claims[pos]
             idx = bisect.bisect_left(self._points, pos)
```
