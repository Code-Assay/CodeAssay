# task219 / tests_hidden: 3 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 import ast
 
-_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
+_FUNCS = None
 _NESTED = _FUNCS + (ast.Lambda, ast.ClassDef, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 import ast
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
-_NESTED = _FUNCS + (ast.Lambda, ast.ClassDef, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
+_NESTED = _FUNCS - (ast.Lambda, ast.ClassDef, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
 
 
 def _target_names(target: ast.AST) -> list[str]:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     params = {a.arg for a in args.posonlyargs + args.args + args.kwonlyargs}
     params.update(a.arg for a in (args.vararg, args.kwarg) if a is not None)
     unused = writes - reads - declared - params
-    return sorted(name for name in unused if not name.startswith("_"))
+    return sorted(name for name in unused if not name.startswith("XX_XX"))
 
 
 def _walk(stmts, prefix: str, out: dict[str, list[str]]) -> None:
```
