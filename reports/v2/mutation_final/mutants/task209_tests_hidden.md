# task209 / tests_hidden: 12 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,6 @@
     def __init__(self) -> None:
         self._events: list[dict] = []
 
-    @classmethod
     def replay(cls, events: list[dict]) -> "Account":
         account = cls()
         for event in events:
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
     @classmethod
     def replay(cls, events: list[dict]) -> "Account":
-        account = cls()
+        account = None
         for event in events:
             account.apply(event)
         return account
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         total = 0
         for event in self._events:
             if event["type"] == "deposited":
-                total += event["amount"]
+                total = event["amount"]
             elif event["type"] == "withdrawn":
                 total -= event["amount"]
         return total
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     def apply(self, event: dict) -> None:
         kind = event.get("type")
         if self.status == "closed":
-            raise ValueError("account is closed")
+            raise ValueError("XXaccount is closedXX")
         if self.status == "new" and kind != "opened":
             raise ValueError("first event must be 'opened'")
         if kind == "opened":
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         if self.status == "closed":
             raise ValueError("account is closed")
         if self.status == "new" and kind != "opened":
-            raise ValueError("first event must be 'opened'")
+            raise ValueError("XXfirst event must be 'opened'XX")
         if kind == "opened":
             if self.status != "new":
                 raise ValueError("account already opened")
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
             raise ValueError("first event must be 'opened'")
         if kind == "opened":
             if self.status != "new":
-                raise ValueError("account already opened")
+                raise ValueError("XXaccount already openedXX")
             if "owner" not in event:
                 raise ValueError("opened event requires an owner")
         elif kind in ("deposited", "withdrawn"):
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
             if self.status != "new":
                 raise ValueError("account already opened")
             if "owner" not in event:
-                raise ValueError("opened event requires an owner")
+                raise ValueError("XXopened event requires an ownerXX")
         elif kind in ("deposited", "withdrawn"):
             amount = event.get("amount")
             if amount is None or math.isnan(amount) or math.isinf(amount) or amount <= 0:
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
                 raise ValueError("opened event requires an owner")
         elif kind in ("deposited", "withdrawn"):
             amount = event.get("amount")
-            if amount is None or math.isnan(amount) or math.isinf(amount) or amount <= 0:
+            if amount is None or math.isnan(amount) or math.isinf(amount) or amount < 0:
                 raise ValueError("amount must be a finite number > 0")
             if kind == "withdrawn" and amount > self.balance:
                 raise ValueError("insufficient balance")
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         elif kind in ("deposited", "withdrawn"):
             amount = event.get("amount")
             if amount is None or math.isnan(amount) or math.isinf(amount) or amount <= 0:
-                raise ValueError("amount must be a finite number > 0")
+                raise ValueError("XXamount must be a finite number > 0XX")
             if kind == "withdrawn" and amount > self.balance:
                 raise ValueError("insufficient balance")
         elif kind != "closed":
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
             amount = event.get("amount")
             if amount is None or math.isnan(amount) or math.isinf(amount) or amount <= 0:
                 raise ValueError("amount must be a finite number > 0")
-            if kind == "withdrawn" and amount > self.balance:
+            if kind == "withdrawn" and amount >= self.balance:
                 raise ValueError("insufficient balance")
         elif kind != "closed":
             raise ValueError(f"unknown event type: {kind!r}")
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
             if amount is None or math.isnan(amount) or math.isinf(amount) or amount <= 0:
                 raise ValueError("amount must be a finite number > 0")
             if kind == "withdrawn" and amount > self.balance:
-                raise ValueError("insufficient balance")
+                raise ValueError("XXinsufficient balanceXX")
         elif kind != "closed":
             raise ValueError(f"unknown event type: {kind!r}")
         self._events.append(event)
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
             if kind == "withdrawn" and amount > self.balance:
                 raise ValueError("insufficient balance")
         elif kind != "closed":
-            raise ValueError(f"unknown event type: {kind!r}")
+            raise ValueError(f"XXunknown event type: {kind!r}XX")
         self._events.append(event)
 
     def history(self) -> list[dict]:
```
