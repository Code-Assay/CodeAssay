# task323 / tests: 13 surviving mutants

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
