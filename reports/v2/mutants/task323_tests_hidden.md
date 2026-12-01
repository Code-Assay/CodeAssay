# task323 / tests_hidden: 24 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 @functools.total_ordering
 class Money:
-    __slots__ = ("amount", "currency")
+    __slots__ = None
 
     def __init__(self, amount: int, currency: str) -> None:
         if isinstance(amount, bool) or not isinstance(amount, int):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     __slots__ = ("amount", "currency")
 
     def __init__(self, amount: int, currency: str) -> None:
-        if isinstance(amount, bool) or not isinstance(amount, int):
+        if isinstance(amount, bool) and not isinstance(amount, int):
             raise TypeError("amount must be int")
         if not isinstance(currency, str):
             raise TypeError("currency must be str")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 
     def __init__(self, amount: int, currency: str) -> None:
         if isinstance(amount, bool) or not isinstance(amount, int):
-            raise TypeError("amount must be int")
+            raise TypeError("XXamount must be intXX")
         if not isinstance(currency, str):
             raise TypeError("currency must be str")
         if not _CURRENCY.fullmatch(currency):
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         if isinstance(amount, bool) or not isinstance(amount, int):
             raise TypeError("amount must be int")
         if not isinstance(currency, str):
-            raise TypeError("currency must be str")
+            raise TypeError("XXcurrency must be strXX")
         if not _CURRENCY.fullmatch(currency):
             raise ValueError(f"invalid currency: {currency!r}")
         object.__setattr__(self, "amount", amount)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         if not isinstance(currency, str):
             raise TypeError("currency must be str")
         if not _CURRENCY.fullmatch(currency):
-            raise ValueError(f"invalid currency: {currency!r}")
+            raise ValueError(f"XXinvalid currency: {currency!r}XX")
         object.__setattr__(self, "amount", amount)
         object.__setattr__(self, "currency", currency)
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         object.__setattr__(self, "currency", currency)
 
     def __setattr__(self, name: str, value: Any) -> None:
-        raise AttributeError("Money is immutable")
+        raise AttributeError("XXMoney is immutableXX")
 
     def __delattr__(self, name: str) -> None:
         raise AttributeError("Money is immutable")
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
         raise AttributeError("Money is immutable")
 
     def __delattr__(self, name: str) -> None:
-        raise AttributeError("Money is immutable")
+        raise AttributeError("XXMoney is immutableXX")
 
     @classmethod
     def from_decimal(cls, text: str, currency: str) -> "Money":
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         try:
             value = Decimal(text)
         except (InvalidOperation, TypeError, ValueError):
-            raise ValueError(f"not a decimal number: {text!r}")
+            raise ValueError(f"XXnot a decimal number: {text!r}XX")
         if not value.is_finite() or -value.as_tuple().exponent > 2:
             raise ValueError("at most two fraction digits allowed")
         return cls(int(value * 100), currency)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         except (InvalidOperation, TypeError, ValueError):
             raise ValueError(f"not a decimal number: {text!r}")
         if not value.is_finite() or -value.as_tuple().exponent > 2:
-            raise ValueError("at most two fraction digits allowed")
+            raise ValueError("XXat most two fraction digits allowedXX")
         return cls(int(value * 100), currency)
 
     def _same(self, other: Any) -> None:
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 
     def _same(self, other: Any) -> None:
         if not isinstance(other, Money):
-            raise TypeError("expected Money")
+            raise TypeError("XXexpected MoneyXX")
         if other.currency != self.currency:
             raise CurrencyMismatch(f"{self.currency} vs {other.currency}")
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         if not isinstance(other, Money):
             raise TypeError("expected Money")
         if other.currency != self.currency:
-            raise CurrencyMismatch(f"{self.currency} vs {other.currency}")
+            raise CurrencyMismatch(f"XX{self.currency} vs {other.currency}XX")
 
     def __eq__(self, other: object) -> bool:
         return isinstance(other, Money) and (self.amount, self.currency) == (other.amount, other.currency)
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
 
     def __add__(self, other: "Money") -> "Money":
         self._same(other)
-        return Money(self.amount + other.amount, self.currency)
+        return Money(self.amount - other.amount, self.currency)
 
     def __sub__(self, other: "Money") -> "Money":
         self._same(other)
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
 
     def __sub__(self, other: "Money") -> "Money":
         self._same(other)
-        return Money(self.amount - other.amount, self.currency)
+        return Money(self.amount + other.amount, self.currency)
 
     def __mul__(self, factor: float) -> "Money":
         if isinstance(factor, bool) or not isinstance(factor, (int, float)):
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
 
     def __mul__(self, factor: float) -> "Money":
         if isinstance(factor, bool) or not isinstance(factor, (int, float)):
-            raise TypeError("factor must be int or float")
+            raise TypeError("XXfactor must be int or floatXX")
         product = Decimal(self.amount) * Decimal(str(factor))
         return Money(int(product.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN)), self.currency)
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -71,7 +71,7 @@
         return self.amount < other.amount
 
     def allocate(self, ratios: list[int]) -> list["Money"]:
-        if not isinstance(ratios, list) or any(isinstance(r, bool) or not isinstance(r, int) for r in ratios):
+        if not isinstance(ratios, list) or any(isinstance(r, bool) and not isinstance(r, int) for r in ratios):
             raise TypeError("ratios must be a list of ints")
         total = sum(ratios)
         if not ratios or any(r < 0 for r in ratios) or total <= 0:
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -71,7 +71,7 @@
         return self.amount < other.amount
 
     def allocate(self, ratios: list[int]) -> list["Money"]:
-        if not isinstance(ratios, list) or any(isinstance(r, bool) or not isinstance(r, int) for r in ratios):
+        if not isinstance(ratios, list) and any(isinstance(r, bool) or not isinstance(r, int) for r in ratios):
             raise TypeError("ratios must be a list of ints")
         total = sum(ratios)
         if not ratios or any(r < 0 for r in ratios) or total <= 0:
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
 
     def allocate(self, ratios: list[int]) -> list["Money"]:
         if not isinstance(ratios, list) or any(isinstance(r, bool) or not isinstance(r, int) for r in ratios):
-            raise TypeError("ratios must be a list of ints")
+            raise TypeError("XXratios must be a list of intsXX")
         total = sum(ratios)
         if not ratios or any(r < 0 for r in ratios) or total <= 0:
             raise ValueError("ratios must be non-negative with a positive sum")
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -74,7 +74,7 @@
         if not isinstance(ratios, list) or any(isinstance(r, bool) or not isinstance(r, int) for r in ratios):
             raise TypeError("ratios must be a list of ints")
         total = sum(ratios)
-        if not ratios or any(r < 0 for r in ratios) or total <= 0:
+        if not ratios or any(r < 0 for r in ratios) or total < 0:
             raise ValueError("ratios must be non-negative with a positive sum")
         parts = [self.amount * r // total for r in ratios]
         leftover = self.amount - sum(parts)
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
             raise TypeError("ratios must be a list of ints")
         total = sum(ratios)
         if not ratios or any(r < 0 for r in ratios) or total <= 0:
-            raise ValueError("ratios must be non-negative with a positive sum")
+            raise ValueError("XXratios must be non-negative with a positive sumXX")
         parts = [self.amount * r // total for r in ratios]
         leftover = self.amount - sum(parts)
         for i in range(leftover):
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -83,7 +83,7 @@
         return [Money(p, self.currency) for p in parts]
 
     def __str__(self) -> str:
-        sign = "-" if self.amount < 0 else ""
+        sign = "-" if self.amount <= 0 else ""
         units, cents = divmod(abs(self.amount), 100)
         return f"{sign}{units}.{cents:02d} {self.currency}"
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -83,7 +83,7 @@
         return [Money(p, self.currency) for p in parts]
 
     def __str__(self) -> str:
-        sign = "-" if self.amount < 0 else ""
+        sign = "-" if self.amount < 1 else ""
         units, cents = divmod(abs(self.amount), 100)
         return f"{sign}{units}.{cents:02d} {self.currency}"
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -83,7 +83,7 @@
         return [Money(p, self.currency) for p in parts]
 
     def __str__(self) -> str:
-        sign = "-" if self.amount < 0 else ""
+        sign = "-" if self.amount < 0 else "XXXX"
         units, cents = divmod(abs(self.amount), 100)
         return f"{sign}{units}.{cents:02d} {self.currency}"
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -84,7 +84,7 @@
 
     def __str__(self) -> str:
         sign = "-" if self.amount < 0 else ""
-        units, cents = divmod(abs(self.amount), 100)
+        units, cents = divmod(abs(self.amount), 101)
         return f"{sign}{units}.{cents:02d} {self.currency}"
 
     def __repr__(self) -> str:
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -88,5 +88,5 @@
         return f"{sign}{units}.{cents:02d} {self.currency}"
 
     def __repr__(self) -> str:
-        return f"Money({self.amount!r}, {self.currency!r})"
+        return f"XXMoney({self.amount!r}, {self.currency!r})XX"
```
