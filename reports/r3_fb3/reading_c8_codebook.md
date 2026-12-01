# Item 8. Codebook for the string-only survivors outside a raise statement

This codebook belongs to `scripts/ext/fb3_reading_c8.py`. It follows section 11 of `SPEC_added_analyses.md`.

## What is classified

The unit is one mutant of `mutation_string_nonraise_full.csv` (234 rows, 80 tasks). Each mutant changes only the text inside a string literal of a reference solution, with one exception that the list holds because of the syntactic rule (task246 mutant 68 changes a flag inside an f-string). Each mutant gets one class.

The description of a task is the `description` field of `tasks/python/<task>/task.yaml`. This is the text that the models received.

## Terms

Public interface. The functions, classes, methods, attributes, parameters and default values that the description names. Names that start with an underscore are not part of it, and neither are dictionary keys that the description calls private. Standard library calls may be used in a snippet to build an input or to look at a result, for example to create a file or to list a directory.

Observable result. What a caller can see when the public interface is used: return values, the type and the message of an exception, the state of objects that the caller passed in, and the files and database rows that the functions leave behind. In the script this is the text that the snippet prints, plus one line for an exception that leaves the snippet.

Stated. A sentence or a part of a sentence of the description gives the rule. The text is copied word for word into the data file, and the script checks that it occurs in the description.

## Classes and decision rules

| Class | Meaning | Decision rule |
|---|---|---|
| S | Changes behavior that the description states | There is an input through the public interface on which the reference and the mutant give different results, and a text of the description states the rule that the mutant breaks on this input. |
| U | Changes observable behavior that the description does not state | There is an input through the public interface on which the two results differ, and no text of the description states the rule. The description sentence is recorded as "not stated". |
| N | No observable difference found | No input with different results was found. The reason gives the search (which functions were called with which kinds of input) and why no difference is expected. The search is run by the script and both results are equal. |
| X | Cannot be run | The stored diff cannot be applied, or the mutated module fails at import. The error is recorded. |

Every S and every U needs two different results recorded by the script. A class without an execution is not allowed. If no differing input is found after a real attempt, the class is N. An N says that no difference was found, and it does not say that the mutant is equivalent.

## Borderline rules

Rules 1 to 5 were fixed before the main pass. Rules 6 to 10 were added during the main pass, each when the first case of its kind came up. After the main pass all 234 classes were compared once more with the final rules.

1. A changed dictionary key, token, table entry or output format that the description gives in its rules or shows in its worked example counts as S.
2. A changed text of an error message counts as U, unless the description gives the text. The same holds for the text of a representation (`__repr__`) that the description does not mention. If the mutant changes the type of the exception and the description states the type, the class is S.
3. A docstring, a name that starts with an underscore, an unused value and a value that a subclass always replaces count as N, after a search that shows equal results.
4. A changed default value of a parameter that the description gives in the signature counts as S when a call that leaves the default shows a difference.
5. A changed set of characters or words counts as N when the set is the same after the change (for example the added letter X is already in the set), and as S when the added or removed member changes a result for which the description gives the set.
6. When the mutant only moves an error from an explicit check to a later statement, and the type of the exception stays the one the description asks for, the class is U, because only the message differs.
7. When the description states a rule in general words and the differing input is a special case that the description does not name, the class is S and the reason says on which reading it rests. Examples are a try statement with `except*` for a rule on try statements, and an empty origin string for a rule on every origin. These S are marked with the tag `reading` in the data file, so they can be counted apart. In doubt between S and U the class is S, because S is the class that the item asks about.
8. The name of a temporary file that the description leaves open counts as U when a snippet can show it through the file system. The key of a private entry in an instance `__dict__` counts as N by rule 3.
9. When the description says that the changes of a failing call are undone, and the mutant still undoes them and only lets another exception leave the method, the class is U. When the changes are no longer undone, the class is S.
10. A difference that shows only when the public interface is used in a way that the description does not cover (for example a descriptor that is attached after the class was created) counts as U.

## Trial on ten mutants

The trial used the first ten rows of the list. They stay in the list with their final class.

| Task | Mutant | Changed line | Final class |
|---|---|---|---|
| task200 | 21 | `theme = ""` | U |
| task207 | 17 | `symbol = ""` | N |
| task211 | 56 | `if kind == "required":` | N |
| task213 | 4 | `_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())` | S |
| task216 | 3 | `_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())` | S |
| task217 | 18 | `if alias.name != "*":` | N |
| task225 | 61 | `tmp = self._path + ".tmp"` | U |
| task230 | 49 | `assignments = ", ".join(f"{_ident(name)} = ?" for name in changes)` | S |
| task234 | 39 | `if hmac.compare_digest(digest, str(record.get("hash", ""))):` | N |
| task235 | 4 | `return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")` | N |

## Two examples per class, taken from the trial

S, task230 mutant 49. The literal joins the column assignments of an UPDATE statement. `update(1, {'name': 'z', 'age': 6})` works on the reference and raises `sqlite3.OperationalError` on the mutant. The description says that update "runs an UPDATE that sets the given columns to their values with all values bound as parameters". The tests of the task update one column at a time, where there is no difference.

S, task213 mutant 4. The literal is the name `TryStar` in a `hasattr` call. For a function with a `try` and `except*` statement the reference returns depth 1 and the mutant depth 0. The description says that "The bodies of if, for, async for, while, with, async with, try, and match statements add one level". This S rests on reading "try" as covering the `except*` form (rule 7).

U, task200 mutant 21. The literal is the value of the `theme` attribute on the base class `WidgetFactory`. `WidgetFactory.theme` is `''` on the reference and `'XXXX'` on the mutant. The description gives the theme of the two concrete factories only, and both give the same results.

U, task225 mutant 61. The literal is the suffix of the temporary file of `compact()`. When a file with that name is already in the directory, the reference replaces it and the mutant leaves it. The description asks for a temporary file in the same directory and gives no name (rule 8).

N, task207 mutant 17. The literal is the default `symbol` of the private base class `_FieldSpec`. Every concrete spec sets its own symbol or its own `describe()`. Search: `describe()` of the four concrete specs and of and, or and not combinations, and `filter_items`. Equal results.

N, task211 mutant 56. The literal is the kind name `"required"` in a comparison inside `validate`. With the mutant a required rule of a present field reaches the private checker, which returns None for a kind it does not know. Search: `validate()` with required fields present, absent, and combined with type, min, max and matches rules. Equal results.

X. No mutant of the trial and no mutant of the full list is of class X. All 234 diffs apply and all 234 mutated modules import. A diff that does not apply would be recorded with the message of the apply function ("removed line does not match source line N"), and an import failure with the last line of the error (for example "SyntaxError: ...").

## How the evidence is stored

- `reading_c8_snippets.json` holds, per mutant, the class, the snippet, the description text for S, the reason, and the tags.
- `scripts/ext/fb3_reading_c8.py` applies each stored diff to a copy of the reference solution in a temporary directory, runs the snippet on the reference and on the mutant in separate subprocesses with a time limit of 30 seconds, and writes both results to `reading_c8_strings.csv`. It stops with an error list and writes nothing when an S or U has equal results, an N has different results, an S has a text that is not in the description, or an entry is missing.
- The snippets were written to be small. For S and U one differing input is enough. For N the snippet holds the whole search.

## Limits

- One reader made the classification. The check by an author on `reading_c8_check40.csv` is a separate step.
- The results come from one Python version on one platform (stated in `reading_c8.md`). The `except*` cases need Python 3.11 or later. Messages that the standard library writes can differ between versions.
- The split between S and U depends on how closely a sentence must fit the input. Rule 7 makes this visible through the tag `reading`.
- N rests on a search that a reader designed for the changed line. It is not a proof of equivalence.
