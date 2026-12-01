# Item 8. Classification of the string-only survivors outside a raise statement

Written by `scripts/ext/fb3_reading_c8.py`. Do not edit by hand.

The list is `mutation_string_nonraise_full.csv`: 234 string-only survivors of the full suites outside a raise statement, on 80 of the 201 new tasks. All 234 were classified, so there is no sampling error. The classes and their rules are in `reading_c8_codebook.md`. This is one classification by one reader. The check of a subsample by an author (`reading_c8_check40.csv`) is not done yet.

Each mutant was applied to a copy of the reference solution. A short snippet that uses the public interface named in the task description was run on the reference and on the mutant. The snippets are in `reading_c8_snippets.json` and both results are in `reading_c8_strings.csv`. Every S and every U rests on two different results recorded by the script. Every N rests on a snippet that gave the same result on both, with the search described in the reason column. An N says that no difference was found. It does not say that none exists.

## Counts per class

| Class | Meaning | Mutants | Share | Tasks |
|---|---|---|---|---|
| S | changes behavior that the description states | 113 | 48.3% | 43 |
| U | changes observable behavior that the description does not state | 79 | 33.8% | 34 |
| N | no observable difference found | 42 | 17.9% | 22 |
| X | cannot be run | 0 | 0.0% | 0 |
| Total | | 234 | 100.0% | 80 |

S and U together: 192 of 234 (82.1%) change a result that can be seen through the public interface.

## Counts per category

| Category | S | U | N | X | Total | Tasks | Tasks with S |
|---|---|---|---|---|---|---|---|
| CAT | 4 | 11 | 3 | 0 | 18 | 9 | 4 |
| CCA | 1 | 7 | 0 | 0 | 8 | 6 | 1 |
| DBS | 9 | 15 | 0 | 0 | 24 | 8 | 4 |
| FIO | 7 | 5 | 2 | 0 | 14 | 9 | 5 |
| ODP | 0 | 21 | 4 | 0 | 25 | 10 | 0 |
| SPT | 46 | 6 | 14 | 0 | 66 | 9 | 9 |
| TCQ | 20 | 1 | 5 | 0 | 26 | 12 | 11 |
| WNT | 26 | 13 | 14 | 0 | 53 | 17 | 9 |
| Total | 113 | 79 | 42 | 0 | 234 | 80 | 43 |

## Notes on the classes

- Of the 113 S mutants, 12 rest on a reading of the description that the reason column states (tag `reading`), for example that 'try' covers the except* form. If these were counted as U, S would be 101 and U would be 91. They lie on 11 tasks: task213:4, task216:3, task256:6, task301:1, task332:59, task333:33, task336:3, task342:76, task358:13, task381:29, task383:105, task383:116.
- Of the 79 U mutants, 68 change only the text of an error message or of an exception (tag `message_text`), with the exception type that the description asks for unchanged. The other 11 are: task200:21, task225:61, task255:1, task270:10, task275:80, task275:134, task321:4, task341:7, task351:47, task351:63, task351:83.
- The snippets were run with the Python version given below. Some results depend on it: the except* form needs Python 3.11 or later, and the message of an error raised by the standard library can differ between versions and platforms.
- Python: 3.12. Platform: darwin.

## Full suite on the mutants when run again

The list holds mutants that the mutation tool stored as survivors of the full suite. `mutation.md` section 1.5 reports that for some stored survivors the full suite fails when the runner command is run again on the mutant. The exit code of that rerun is copied from `mutation_import_check.csv` into the column `full_suite_rerun_exit_code` (0 all tests pass, 1 a test fails).

| Class | Exit code 0 | Exit code 1 | Other or missing |
|---|---|---|---|
| S | 106 | 7 | 0 |
| U | 79 | 0 | 0 |
| N | 42 | 0 | 0 |
| X | 0 | 0 | 0 |
| Total | 227 | 7 | 0 |

Mutants with exit code 1 on rerun: task313:2 (S), task313:3 (S), task313:4 (S), task313:5 (S), task313:6 (S), task313:8 (S), task313:10 (S). The frozen full suite detects these today, so they are survivors in the stored status of the tool only.

## Tasks concerned

- Tasks with at least one S mutant: 43. task213, task216, task230, task235, task239, task240, task243, task245, task246, task250, task256, task268, task272, task273, task275, task277, task300, task301, task302, task304, task308, task310, task311, task313, task331, task332, task333, task335, task336, task337, task339, task341, task342, task350, task351, task358, task360, task375, task380, task381, task383, task384, task401.
- Tasks with at least one U mutant: 34. task200, task225, task242, task244, task248, task249, task255, task257, task261, task270, task273, task275, task302, task317, task318, task321, task324, task327, task328, task341, task344, task347, task351, task352, task362, task369, task372, task375, task379, task381, task385, task389, task390, task402.
- Tasks with at least one N mutant: 22. task207, task211, task217, task234, task235, task246, task248, task252, task269, task275, task304, task311, task313, task321, task325, task342, task366, task378, task380, task383, task384, task398.
- Tasks with at least one X mutant: 0.
- Tasks where every listed mutant is N: 10.

## S mutants by task

For each mutant: the number, the changed line, the text of the description that states the rule, and the two results.

### task213 (TCQ, 1 S)

- Mutant 4. `_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "XXTryStarXX") else ())`
  - Description: "The bodies of if, for, async for, while, with, async with, try, and match statements add one level"
  - Reference: `{'f': 1} ['f']`
  - Mutant: `{'f': 0} []`
  - On Python 3.11 or later a try statement with except* is parsed as ast.TryStar. The mutant no longer treats it as a try statement, so its body adds no level. The class S rests on reading 'try' in the description as covering the except* form.

### task216 (TCQ, 1 S)

- Mutant 3. `_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "XXTryStarXX") else ())`
  - Description: "the body, each except handler, the else part, and the finally part of try"
  - Reference: `[4]`
  - Mutant: `[]`
  - On Python 3.11 or later a try statement with except* is parsed as ast.TryStar. The mutant no longer scans its blocks, so the statement after return is not reported. The class S rests on reading 'try' in the description as covering the except* form.

### task230 (DBS, 1 S)

- Mutant 49. `assignments = "XX, XX".join(f"{_ident(name)} = ?" for name in changes)`
  - Description: "update(row_id: int, changes: dict) -> None runs an UPDATE that sets the given columns to their values with all values bound as parameters"
  - Reference: `{'id': 1, 'name': 'z', 'age': 6}`
  - Mutant: `RAISED OperationalError: near "XX": syntax error`
  - The literal joins the column assignments of the UPDATE statement. With two or more columns in changes the mutant builds invalid SQL and update() raises sqlite3.OperationalError. With one column there is no difference.

### task235 (CAT, 1 S)

- Mutant 66. `for claim in ("exp", "XXnbfXX"):`
  - Description: "An exp or nbf claim that is present but not a finite int or float (bool, NaN, and infinity excluded) raises InvalidTokenError."
  - Reference: `InvalidTokenError\nInvalidTokenError`
  - Mutant: `TypeError\n{'nbf': True}`
  - With the mutant the type check of the nbf claim is skipped. A text value raises TypeError and a bool value is accepted, where the reference raises InvalidTokenError in both cases.

### task239 (CAT, 1 S)

- Mutant 4. `"upper": "XXABCDEFGHIJKLMNOPQRSTUVWXYZXX",`
  - Description: "upper = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
  - Reference: `AAA`
  - Mutant: `XXX`
  - The mutant puts 'XX' before and after the upper alphabet, so the first element is 'X' and the alphabet has 30 entries with 'X' three times. An rng that returns the first element gives 'XXX' where the reference gives 'AAA'.

### task240 (CAT, 1 S)

- Mutant 14. `return base64.urlsafe_b64encode(raw).decode().rstrip("XX=XX")`
  - Description: "returns the token base64.urlsafe_b64encode(raw).decode() with trailing '=' removed (32 characters)"
  - Reference: `32 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAX`
  - Mutant: `31 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA`
  - The mutant strips trailing 'X' as well as '='. Random bytes whose last six bits are 010111 give a token that ends in 'X', and the mutant returns 31 characters where the reference returns 32. With random bytes this happens for about one token in 64.

### task243 (WNT, 5 S)

- Mutant 5. `FLAG_DIRECTIVES = {"XXno-cacheXX", "no-store", "must-revalidate", "private", "public", "immutable"}`
  - Description: "The directives no-cache, no-store, must-revalidate, private, public, and immutable are stored as True whether or not a value is present."
  - Reference: `{'no-cache': True}`
  - Mutant: `{'no-cache': 'abc'}`
  - The mutant removes no-cache from the set of flag directives. With a value present the directive is then stored as the raw string where the reference stores True.
- Mutant 6. `FLAG_DIRECTIVES = {"no-cache", "XXno-storeXX", "must-revalidate", "private", "public", "immutable"}`
  - Description: "The directives no-cache, no-store, must-revalidate, private, public, and immutable are stored as True whether or not a value is present."
  - Reference: `{'no-store': True}`
  - Mutant: `{'no-store': 'abc'}`
  - The mutant removes no-store from the set of flag directives. With a value present the directive is then stored as the raw string where the reference stores True.
- Mutant 7. `FLAG_DIRECTIVES = {"no-cache", "no-store", "XXmust-revalidateXX", "private", "public", "immutable"}`
  - Description: "The directives no-cache, no-store, must-revalidate, private, public, and immutable are stored as True whether or not a value is present."
  - Reference: `{'must-revalidate': True}`
  - Mutant: `{'must-revalidate': 'abc'}`
  - The mutant removes must-revalidate from the set of flag directives. With a value present the directive is then stored as the raw string where the reference stores True.
- Mutant 9. `FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "XXpublicXX", "immutable"}`
  - Description: "The directives no-cache, no-store, must-revalidate, private, public, and immutable are stored as True whether or not a value is present."
  - Reference: `{'public': True}`
  - Mutant: `{'public': 'abc'}`
  - The mutant removes public from the set of flag directives. With a value present the directive is then stored as the raw string where the reference stores True.
- Mutant 10. `FLAG_DIRECTIVES = {"no-cache", "no-store", "must-revalidate", "private", "public", "XXimmutableXX"}`
  - Description: "The directives no-cache, no-store, must-revalidate, private, public, and immutable are stored as True whether or not a value is present."
  - Reference: `{'immutable': True}`
  - Mutant: `{'immutable': 'abc'}`
  - The mutant removes immutable from the set of flag directives. With a value present the directive is then stored as the raw string where the reference stores True.

### task245 (WNT, 1 S)

- Mutant 25. `if not size_text or any(c not in b"XX0123456789abcdefABCDEFXX" for c in size_text):`
  - Description: "The size line is a hexadecimal number (either case) made only of hexadecimal digits, with no sign, prefix, or underscore"
  - Reference: `RAISED ValueError: invalid chunk size: b'0X1'`
  - Mutant: `(b'x', {})`
  - The mutant adds 'X' to the bytes allowed in a size line. A size line with the prefix 0X then passes the check and int(text, 16) accepts it, so the body is decoded where the reference raises ValueError.

### task246 (WNT, 2 S)

- Mutant 43. `if body[0] in "XX+?XX":`
  - Description: "Without an operator (simple expansion), each variable's value is converted with str() and percent-encoded as UTF-8"
  - Reference: `v\n1`
  - Mutant: `RAISED ValueError: invalid variable name: ''`
  - The mutant treats a leading 'X' as an operator. A variable named X then raises ValueError, and a variable whose name starts with X is looked up without the X.
- Mutant 68. `return "?" + "&".join(f"{n}={_value(v, True)}" for n, v in present)`
  - Description: "each value encoded as in simple expansion"
  - Reference: `?q=a%2Fb%26c%3Dd`
  - Mutant: `?q=a/b&c=d`
  - The changed line is an f-string, and the change is the flag False to True inside it, so this mutant is not a change of text. The mutant keeps reserved characters in a query value where the reference encodes them.

### task250 (WNT, 12 S)

- Mutant 1. `_DAYS = ["XXMonXX", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Mon, 07 Nov 1994 08:49:37 GMT\n784198177`
  - Mutant: `XXMonXX, 07 Nov 1994 08:49:37 GMT\nRAISED ValueError: weekday 'Mon' does not match the date`
  - The mutant changes the weekday name Mon to XXMonXX. format_http_date writes the changed name for a date with that weekday, and parse_http_date raises ValueError for the correct text.
- Mutant 6. `_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "XXSatXX", "Sun"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Sat, 05 Nov 1994 08:49:37 GMT\n784025377`
  - Mutant: `XXSatXX, 05 Nov 1994 08:49:37 GMT\nRAISED ValueError: weekday 'Sat' does not match the date`
  - The mutant changes the weekday name Sat to XXSatXX. format_http_date writes the changed name for a date with that weekday, and parse_http_date raises ValueError for the correct text.
- Mutant 9. `_FULL_DAYS = ["XXMondayXX", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]`
  - Description: "the obsolete RFC 850 form 'Sunday, 06-Nov-94 08:49:37 GMT' (full weekday name, day-month-two-digit-year joined by hyphens, the literal 'GMT')"
  - Reference: `784198177`
  - Mutant: `RAISED ValueError: the RFC 850 form needs a full weekday name`
  - The mutant changes the full weekday name Monday. parse_http_date then raises ValueError for a correct RFC 850 date on that weekday.
- Mutant 11. `_FULL_DAYS = ["Monday", "Tuesday", "XXWednesdayXX", "Thursday", "Friday", "Saturday", "Sunday"]`
  - Description: "the obsolete RFC 850 form 'Sunday, 06-Nov-94 08:49:37 GMT' (full weekday name, day-month-two-digit-year joined by hyphens, the literal 'GMT')"
  - Reference: `784370977`
  - Mutant: `RAISED ValueError: the RFC 850 form needs a full weekday name`
  - The mutant changes the full weekday name Wednesday. parse_http_date then raises ValueError for a correct RFC 850 date on that weekday.
- Mutant 19. `_MONTHS = ["Jan", "Feb", "XXMarXX", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Tue, 14 Mar 1995 08:49:37 GMT\n795170977`
  - Mutant: `Tue, 14 XXMarXX 1995 08:49:37 GMT\nRAISED ValueError: unknown month: 'Mar'`
  - The mutant changes the month name Mar to XXMarXX. format_http_date writes the changed name for a date with that month, and parse_http_date raises ValueError for the correct text.
- Mutant 20. `_MONTHS = ["Jan", "Feb", "Mar", "XXAprXX", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Fri, 14 Apr 1995 08:49:37 GMT\n797849377`
  - Mutant: `Fri, 14 XXAprXX 1995 08:49:37 GMT\nRAISED ValueError: unknown month: 'Apr'`
  - The mutant changes the month name Apr to XXAprXX. format_http_date writes the changed name for a date with that month, and parse_http_date raises ValueError for the correct text.
- Mutant 21. `_MONTHS = ["Jan", "Feb", "Mar", "Apr", "XXMayXX", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Sun, 14 May 1995 08:49:37 GMT\n800441377`
  - Mutant: `Sun, 14 XXMayXX 1995 08:49:37 GMT\nRAISED ValueError: unknown month: 'May'`
  - The mutant changes the month name May to XXMayXX. format_http_date writes the changed name for a date with that month, and parse_http_date raises ValueError for the correct text.
- Mutant 22. `_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "XXJunXX", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Wed, 14 Jun 1995 08:49:37 GMT\n803119777`
  - Mutant: `Wed, 14 XXJunXX 1995 08:49:37 GMT\nRAISED ValueError: unknown month: 'Jun'`
  - The mutant changes the month name Jun to XXJunXX. format_http_date writes the changed name for a date with that month, and parse_http_date raises ValueError for the correct text.
- Mutant 23. `_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "XXJulXX", "Aug", "Sep", "Oct", "Nov", "Dec"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Fri, 14 Jul 1995 08:49:37 GMT\n805711777`
  - Mutant: `Fri, 14 XXJulXX 1995 08:49:37 GMT\nRAISED ValueError: unknown month: 'Jul'`
  - The mutant changes the month name Jul to XXJulXX. format_http_date writes the changed name for a date with that month, and parse_http_date raises ValueError for the correct text.
- Mutant 24. `_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "XXAugXX", "Sep", "Oct", "Nov", "Dec"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Mon, 14 Aug 1995 08:49:37 GMT\n808390177`
  - Mutant: `Mon, 14 XXAugXX 1995 08:49:37 GMT\nRAISED ValueError: unknown month: 'Aug'`
  - The mutant changes the month name Aug to XXAugXX. format_http_date writes the changed name for a date with that month, and parse_http_date raises ValueError for the correct text.
- Mutant 25. `_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "XXSepXX", "Oct", "Nov", "Dec"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Thu, 14 Sep 1995 08:49:37 GMT\n811068577`
  - Mutant: `Thu, 14 XXSepXX 1995 08:49:37 GMT\nRAISED ValueError: unknown month: 'Sep'`
  - The mutant changes the month name Sep to XXSepXX. format_http_date writes the changed name for a date with that month, and parse_http_date raises ValueError for the correct text.
- Mutant 26. `_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "XXOctXX", "Nov", "Dec"]`
  - Description: "format_http_date returns the IMF-fixdate form for a non-negative int timestamp"
  - Reference: `Sat, 14 Oct 1995 08:49:37 GMT\n813660577`
  - Mutant: `Sat, 14 XXOctXX 1995 08:49:37 GMT\nRAISED ValueError: unknown month: 'Oct'`
  - The mutant changes the month name Oct to XXOctXX. format_http_date writes the changed name for a date with that month, and parse_http_date raises ValueError for the correct text.

### task256 (CCA, 1 S)

- Mutant 6. `state = {"last": None, "XXresultXX": None}`
  - Description: "a call inside the interval does not run the function and returns the stored result of the last run"
  - Reference: `first call raised\nNone 1`
  - Mutant: `first call raised\nRAISED KeyError: 'result'`
  - The mutant changes the key under which the start value of the stored result is kept. When the first run raises, no result is stored, and a call inside the interval raises KeyError('result') where the reference returns the stored result None. The description does not give None as the value before the first successful run. The class S rests on the stated rule that such a call returns and does not raise.

### task268 (FIO, 1 S)

- Mutant 14. `line = raw.rstrip("XX\r\nXX")`
  - Description: "Each line has trailing '\r' and '\n' characters removed"
  - Reference: `([{'k': 'AX'}, {'k': 'XX'}], [])`
  - Mutant: `([{'k': 'A'}], [(2, 'no match')])`
  - The mutant strips trailing 'X' characters as well as line ends. A line that ends in X loses that text, so the record holds a shorter value or the line no longer matches.

### task272 (FIO, 2 S)

- Mutant 8. `_BOOLS = {"true", "XXfalseXX", "yes", "no"}`
  - Description: "else 'bool' when every value lowercased is one of true, false, yes, no"
  - Reference: `{'flag': {'type': 'bool', 'nulls': 0, 'unique': 2}}`
  - Mutant: `{'flag': {'type': 'str', 'nulls': 0, 'unique': 2}}`
  - The mutant changes 'false' in the set of bool words. A column that holds false is then typed 'str' where the reference gives 'bool'.
- Mutant 32. `def infer_schema(path, sample_rows=None, null_values=("", "NA", "XXnullXX")):`
  - Description: "null_values: tuple[str, ...] = ('', 'NA', 'null')"
  - Reference: `{'n': {'type': 'int', 'nulls': 1, 'unique': 1}}`
  - Mutant: `{'n': {'type': 'str', 'nulls': 0, 'unique': 2}}`
  - The mutant changes 'null' in the default of null_values. A cell 'null' is then counted as a value and not as a null when the caller leaves the default.

### task273 (FIO, 1 S)

- Mutant 17. `relative = user_path.lstrip("XX/XX").lstrip(os.sep)`
  - Description: "the candidate os.path.join(root, user_path) is resolved with os.path.realpath"
  - Reference: `Xa.txt`
  - Mutant: `a.txt`
  - The mutant strips leading 'X' characters from user_path as well as leading separators. A relative path whose first name starts with X resolves to another file.

### task275 (SPT, 4 S)

- Mutant 22. `elif ch in "XX\"'XX":`
  - Description: "a '#' outside a string starts a comment"
  - Reference: `{'X': 1}`
  - Mutant: `RAISED TomlError: line 1: unrecognized value '1 # one'`
  - The mutant treats the letter X outside a string as the start of a string when it looks for a comment. On a line with an X before the '#', the comment is not removed and the value is rejected.
- Mutant 75. `if _FLOAT.match(raw) and ("." in raw or "e" in raw or "XXEXX" in raw):`
  - Description: "a float with a decimal point or an exponent"
  - Reference: `{'a': 100000.0}`
  - Mutant: `RAISED TomlError: line 1: unrecognized value '1E5'`
  - With the mutant a float with an upper-case exponent mark and no decimal point is rejected with TomlError. The description asks for a float with an exponent and does not name the letter, so the class S rests on reading 'exponent' as covering E as well as e.
- Mutant 109. `elif ch == "XX\\XX" and quote == '"':`
  - Description: "an array in square brackets of scalars of one kind, which may span several lines and may end with a trailing comma; commas and square brackets inside the strings of an array are part of the strings"
  - Reference: `{'a': ['"]', 'b']}`
  - Mutant: `RAISED TomlError: line 2: expected 'key = value'`
  - With the mutant the backslash escape is not followed when the end of an array is searched. A string in the array that holds an escaped quote and then a square bracket ends the array too early, and the next line raises TomlError.
- Mutant 111. `elif ch == "\\" and quote == 'XX"XX':`
  - Description: "an array in square brackets of scalars of one kind, which may span several lines and may end with a trailing comma; commas and square brackets inside the strings of an array are part of the strings"
  - Reference: `{'a': ['"]', 'b']}`
  - Mutant: `RAISED TomlError: line 2: expected 'key = value'`
  - With the mutant the backslash escape is not followed when the end of an array is searched. A string in the array that holds an escaped quote and then a square bracket ends the array too early, and the next line raises TomlError.

### task277 (FIO, 1 S)

- Mutant 86. `target = os.path.join(dest, *name.split("XX/XX"))`
  - Description: "unpack returns the relative paths written in archive order"
  - Reference: `1\n['aXX/XXb.txt']\n['aXX/XXb.txt']`
  - Mutant: `1\n['aXX/XXb.txt']\n['a/b.txt']`
  - The mutant splits the stored path on the text 'XX/XX' and not on '/'. For most paths the joined target is the same file. A path that holds 'XX/XX' is written to another place than the relative path that unpack returns.

### task300 (SPT, 2 S)

- Mutant 1. `WHITESPACE = "XX \t\nXX"`
  - Description: "Words are separated by runs of spaces, tabs, and newlines."
  - Reference: `['tar', '-X', 'file', 'aXb']`
  - Mutant: `['tar', '-', 'file', 'a', 'b']`
  - The mutant adds the letter X to the separator characters, so a word is split at every X.
- Mutant 67. `if c == "\\" and i + 1 < n and text[i + 1] in 'XX"\\XX':`
  - Description: "any other backslash inside double quotes is kept literally together with the following character"
  - Reference: `['a\\\\Xb']`
  - Mutant: `['aXb']`
  - The mutant adds X to the characters that a backslash escapes inside double quotes, so the backslash before an X is dropped.

### task301 (SPT, 3 S)

- Mutant 1. `_ESCAPABLE = set("XX*`[]()\\XX")`
  - Description: "a backslash before one of the characters * ` [ ] ( ) or backslash emits that character literally"
  - Reference: `a\\Xb`
  - Mutant: `aXb`
  - The mutant adds X to the characters that a backslash escapes, so the backslash before an X is dropped. The class S rests on reading the list of escapable characters in the description as complete.
- Mutant 91. `close = _scan_to(text, i + 1, "]", "XX[XX")`
  - Description: "'[label](url)' with no nested brackets in the label and no square bracket in the url becomes <a href="url">label</a>"
  - Reference: `<a href="/u">aXb</a>`
  - Mutant: `[aXb](/u)`
  - The mutant stops the search for the closing bracket of a label at the letter X, so a link whose label holds an X is emitted as plain text.
- Mutant 101. `end = _scan_to(text, close + 2, ")", "XX[]XX")`
  - Description: "'[label](url)' with no nested brackets in the label and no square bracket in the url becomes <a href="url">label</a>"
  - Reference: `<a href="/X">a</a>`
  - Mutant: `[a](/X)`
  - The mutant stops the search for the closing parenthesis of a url at the letter X, so a link whose url holds an X is emitted as plain text.

### task302 (SPT, 2 S)

- Mutant 71. `def parse_number(text: str, thousands: str = ",", decimal_mark: str = "XX.XX") -> float:`
  - Description: "text with other characters, an empty text, both a leading and trailing sign, a repeated sign (two minus signs before or after the digits), or parentheses combined with a sign such as '(-1)', raises ValueError"
  - Reference: `RAISED ValueError: not a number`
  - Mutant: `1.5`
  - The mutant changes the default decimal mark of parse_number to 'XX.XX'. Ordinary numbers still parse, because the point is left in place. A text that holds 'XX.XX' is accepted where the reference raises ValueError.
- Mutant 88. `if text.startswith("-") or text.endswith("XX-XX"):`
  - Description: "text with other characters, an empty text, both a leading and trailing sign, a repeated sign (two minus signs before or after the digits), or parentheses combined with a sign such as '(-1)', raises ValueError"
  - Reference: `RAISED ValueError: parentheses and a sign cannot be combined`
  - Mutant: `-1.0`
  - With the mutant a trailing sign inside parentheses is no longer rejected and the text is parsed as -1.0.

### task304 (SPT, 4 S)

- Mutant 6. `for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("XXDTXX", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):`
  - Description: "C G J K Q S X Z to 2"
  - Reference: `M200 D250`
  - Mutant: `M300 D350`
  - The mutant adds X to the letters of digit 3 (D T). This group comes after the group of digit 2 in the loop, so X is coded 3 and not 2.
- Mutant 8. `for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("XXLXX", "4"), ("MN", "5"), ("R", "6")):`
  - Description: "C G J K Q S X Z to 2"
  - Reference: `M200 D250`
  - Mutant: `M400 D450`
  - The mutant adds X to the letters of digit 4 (L). This group comes after the group of digit 2 in the loop, so X is coded 4 and not 2.
- Mutant 10. `for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("XXMNXX", "5"), ("R", "6")):`
  - Description: "C G J K Q S X Z to 2"
  - Reference: `M200 D250`
  - Mutant: `M500 D550`
  - The mutant adds X to the letters of digit 5 (M N). This group comes after the group of digit 2 in the loop, so X is coded 5 and not 2.
- Mutant 12. `for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("XXRXX", "6")):`
  - Description: "C G J K Q S X Z to 2"
  - Reference: `M200 D250`
  - Mutant: `M600 D650`
  - The mutant adds X to the letters of digit 6 (R). This group comes after the group of digit 2 in the loop, so X is coded 6 and not 2.

### task308 (SPT, 3 S)

- Mutant 12. `def depth_profile(text: str, brackets: str = "XX()[]{}XX") -> list:`
  - Description: "depth_profile(text: str, brackets: str = '()[]{}') -> list[int]"
  - Reference: `[0, 0, 0]`
  - Mutant: `RAISED ValueError: unclosed bracket`
  - The mutant changes the default of brackets so that the letter X is a bracket. With the default left in place, a text that holds an X raises ValueError.
- Mutant 26. `def split_outside(text: str, sep: str = ",", brackets: str = "XX()[]{}XX", quotes: str = "\"'") -> list:`
  - Description: "brackets: str = '()[]{}'"
  - Reference: `['aX', 'b']`
  - Mutant: `RAISED ValueError: unclosed bracket`
  - The mutant changes the default of brackets so that the letter X is a bracket. With the default left in place, a text that holds an X raises ValueError.
- Mutant 27. `def split_outside(text: str, sep: str = ",", brackets: str = "()[]{}", quotes: str = "XX\"'XX") -> list:`
  - Description: "quotes: str = '"' + chr(39)"
  - Reference: `['aX', 'b']`
  - Mutant: `RAISED ValueError: unterminated quote`
  - The mutant changes the default of quotes so that the letter X is a quote character. With the default left in place, a text that holds one X raises ValueError for an unterminated quote.

### task310 (SPT, 3 S)

- Mutant 14. `_TERMINALS = "XX.!?XX"`
  - Description: "A sentence ends at a run of one or more of the characters '.', '!' and '?'"
  - Reference: `['He sent a FAX Then he left.']`
  - Mutant: `['He sent a FAX', 'Then he left.']`
  - The mutant adds the letter X to the terminal characters, so a word that ends in X ends a sentence when an uppercase letter follows.
- Mutant 16. `_CLOSERS = "XX\"')]XX"`
  - Description: "optionally followed by closing quotes or closing parentheses (any of " ' ) ])"
  - Reference: `['See fig.X Then go on.']`
  - Mutant: `['See fig.X', 'Then go on.']`
  - The mutant adds the letter X to the closing characters, so a period followed by X and whitespace ends a sentence where the reference sees no boundary.
- Mutant 18. `_OPENERS = "XX\"'([XX"`
  - Description: "A period does not end a sentence when the token immediately before it, lowercased and with any leading opening quotes or parentheses removed, is in abbreviations"
  - Reference: `['Ask Xmr.', 'Smith about it.']`
  - Mutant: `['Ask Xmr. Smith about it.']`
  - The mutant adds the letter X to the opening characters that are removed from the token before a period. The token 'Xmr' then becomes the abbreviation 'mr' and the period no longer ends the sentence.

### task311 (SPT, 1 S)

- Mutant 98. `if ch in _ZERO_WIDTH or unicodedata.category(ch) in ("Cc", "XXCfXX") or unicodedata.combining(ch):`
  - Description: "0 for control characters (categories Cc and Cf)"
  - Reference: `4 0`
  - Mutant: `5 1`
  - The mutant removes the category Cf from the width-0 rule. A format character outside the four listed ones, such as the soft hyphen U+00AD, then has width 1.

### task313 (SPT, 24 S)

- Mutant 2. `UNITS = {w: i for i, w in enumerate(["zero", "XXoneXX", "two", "three", "four", "five", "six", "seven", "eight", "nine",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `1`
  - Mutant: `RAISED ValueError: unknown word 'one'`
  - The mutant changes the word 'one' in the unit table, so the word is unknown and raises ValueError.
- Mutant 3. `UNITS = {w: i for i, w in enumerate(["zero", "one", "XXtwoXX", "three", "four", "five", "six", "seven", "eight", "nine",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `2`
  - Mutant: `RAISED ValueError: unknown word 'two'`
  - The mutant changes the word 'two' in the unit table, so the word is unknown and raises ValueError.
- Mutant 4. `UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "XXthreeXX", "four", "five", "six", "seven", "eight", "nine",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `3`
  - Mutant: `RAISED ValueError: unknown word 'three'`
  - The mutant changes the word 'three' in the unit table, so the word is unknown and raises ValueError.
- Mutant 5. `UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "XXfourXX", "five", "six", "seven", "eight", "nine",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `4`
  - Mutant: `RAISED ValueError: unknown word 'four'`
  - The mutant changes the word 'four' in the unit table, so the word is unknown and raises ValueError.
- Mutant 6. `UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "XXfiveXX", "six", "seven", "eight", "nine",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `5`
  - Mutant: `RAISED ValueError: unknown word 'five'`
  - The mutant changes the word 'five' in the unit table, so the word is unknown and raises ValueError.
- Mutant 7. `UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "XXsixXX", "seven", "eight", "nine",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `6`
  - Mutant: `RAISED ValueError: unknown word 'six'`
  - The mutant changes the word 'six' in the unit table, so the word is unknown and raises ValueError.
- Mutant 8. `UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "XXsevenXX", "eight", "nine",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `7`
  - Mutant: `RAISED ValueError: unknown word 'seven'`
  - The mutant changes the word 'seven' in the unit table, so the word is unknown and raises ValueError.
- Mutant 9. `UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "XXeightXX", "nine",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `8`
  - Mutant: `RAISED ValueError: unknown word 'eight'`
  - The mutant changes the word 'eight' in the unit table, so the word is unknown and raises ValueError.
- Mutant 10. `UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "XXnineXX",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `9`
  - Mutant: `RAISED ValueError: unknown word 'nine'`
  - The mutant changes the word 'nine' in the unit table, so the word is unknown and raises ValueError.
- Mutant 11. `"XXtenXX", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `10`
  - Mutant: `RAISED ValueError: unknown word 'ten'`
  - The mutant changes the word 'ten' in the unit table, so the word is unknown and raises ValueError.
- Mutant 12. `"ten", "XXelevenXX", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `11`
  - Mutant: `RAISED ValueError: unknown word 'eleven'`
  - The mutant changes the word 'eleven' in the unit table, so the word is unknown and raises ValueError.
- Mutant 14. `"ten", "eleven", "twelve", "XXthirteenXX", "fourteen", "fifteen", "sixteen",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `13`
  - Mutant: `RAISED ValueError: unknown word 'thirteen'`
  - The mutant changes the word 'thirteen' in the unit table, so the word is unknown and raises ValueError.
- Mutant 15. `"ten", "eleven", "twelve", "thirteen", "XXfourteenXX", "fifteen", "sixteen",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `14`
  - Mutant: `RAISED ValueError: unknown word 'fourteen'`
  - The mutant changes the word 'fourteen' in the unit table, so the word is unknown and raises ValueError.
- Mutant 16. `"ten", "eleven", "twelve", "thirteen", "fourteen", "XXfifteenXX", "sixteen",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `15`
  - Mutant: `RAISED ValueError: unknown word 'fifteen'`
  - The mutant changes the word 'fifteen' in the unit table, so the word is unknown and raises ValueError.
- Mutant 17. `"ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "XXsixteenXX",`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `16`
  - Mutant: `RAISED ValueError: unknown word 'sixteen'`
  - The mutant changes the word 'sixteen' in the unit table, so the word is unknown and raises ValueError.
- Mutant 18. `"XXseventeenXX", "eighteen", "nineteen"])}`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `17`
  - Mutant: `RAISED ValueError: unknown word 'seventeen'`
  - The mutant changes the word 'seventeen' in the unit table, so the word is unknown and raises ValueError.
- Mutant 19. `"seventeen", "XXeighteenXX", "nineteen"])}`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `18`
  - Mutant: `RAISED ValueError: unknown word 'eighteen'`
  - The mutant changes the word 'eighteen' in the unit table, so the word is unknown and raises ValueError.
- Mutant 27. `TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "XXthirtyXX", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `30`
  - Mutant: `RAISED ValueError: unknown word 'thirty'`
  - The mutant changes the word 'thirty' in the tens table, so the word is unknown and raises ValueError.
- Mutant 29. `TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "XXfiftyXX", "sixty", "seventy", "eighty", "ninety"])}`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `50`
  - Mutant: `RAISED ValueError: unknown word 'fifty'`
  - The mutant changes the word 'fifty' in the tens table, so the word is unknown and raises ValueError.
- Mutant 30. `TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "XXsixtyXX", "seventy", "eighty", "ninety"])}`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `60`
  - Mutant: `RAISED ValueError: unknown word 'sixty'`
  - The mutant changes the word 'sixty' in the tens table, so the word is unknown and raises ValueError.
- Mutant 31. `TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "XXseventyXX", "eighty", "ninety"])}`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `70`
  - Mutant: `RAISED ValueError: unknown word 'seventy'`
  - The mutant changes the word 'seventy' in the tens table, so the word is unknown and raises ValueError.
- Mutant 32. `TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "XXeightyXX", "ninety"])}`
  - Description: "Recognized words: zero, one through nineteen, the tens twenty through ninety, hundred, thousand, million, billion."
  - Reference: `80`
  - Mutant: `RAISED ValueError: unknown word 'eighty'`
  - The mutant changes the word 'eighty' in the tens table, so the word is unknown and raises ValueError.
- Mutant 63. `if "XXzeroXX" in words:`
  - Description: "'zero' combined with any other number word raises ValueError"
  - Reference: `RAISED ValueError: zero cannot be combined with other words`
  - Mutant: `100`
  - With the mutant the check for 'zero' never fires and zero is read as a unit of value 0. 'zero hundred' then gives 100, 'zero thousand' gives 1000 and 'twenty zero' gives 20, where the reference raises ValueError.
- Mutant 92. `if last in ("XXunitXX", "tens"):`
  - Description: "a unit or tens word that cannot follow the previous word (for example 'five three' or 'twenty ten')"
  - Reference: `RAISED ValueError: unexpected tens word 'twenty'`
  - Mutant: `25`
  - With the mutant a tens word after a unit word is accepted, so 'five twenty' gives 25 where the reference raises ValueError.

### task331 (TCQ, 1 S)

- Mutant 27. `return bool(node.module) and node.module.split("XX.XX")[0] in DEBUG_MODULES`
  - Description: "an import statement (import or from-import) that imports the module pdb or ipdb, including dotted forms like pdb.something and aliases (kind 'import')"
  - Reference: `[(1, 'import')]`
  - Mutant: `[]`
  - The mutant no longer cuts the module name of a from-import at the first dot, so a dotted form such as pdb.sub is not reported.

### task332 (TCQ, 1 S)

- Mutant 59. `elif isinstance(getattr(child, "XXbodyXX", None), list):`
  - Description: "at any nesting level, including definitions inside if, for, while, try, and with blocks"
  - Reference: `['line 4: f is missing documentation for b']`
  - Mutant: `[]`
  - The mutant no longer follows child nodes that are not statements and hold a body, which are except handlers and match cases. A function defined in an except handler is then not examined. The class S rests on reading 'inside try blocks' in the description as covering the except handlers of a try statement.

### task333 (TCQ, 1 S)

- Mutant 33. `elif isinstance(getattr(child, "XXbodyXX", None), list):`
  - Description: "for every function or method definition anywhere in the module, including inside if, for, while, try, and with blocks"
  - Reference: `[(4, 'f', 'verbose')]`
  - Mutant: `[]`
  - The mutant no longer follows child nodes that are not statements and hold a body, which are except handlers and match cases. A function defined in an except handler is then not reported. The class S rests on reading 'inside try blocks' in the description as covering the except handlers of a try statement.

### task335 (TCQ, 2 S)

- Mutant 9. `names.add((alias.asname or alias.name).split("XX.XX")[0])`
  - Description: "and by imports (the bound alias)"
  - Reference: `{'declarations': [], 'writes': [], 'reads': ['os']}`
  - Mutant: `{'declarations': [], 'writes': [], 'reads': []}`
  - For 'import os.path' the bound module-level name is os. The mutant records 'os.path' as the name, so a read of os inside a function is not listed.
- Mutant 29. `bound.update((a.asname or a.name).split("XX.XX")[0] for a in node.names)`
  - Description: "a name counts as bound in a function when it is a parameter, is assigned or used as a loop or with-as or except-as target, is defined as a nested function or class, is imported, or is declared global or nonlocal there"
  - Reference: `{'declarations': [], 'writes': [], 'reads': []}`
  - Mutant: `{'declarations': [], 'writes': [], 'reads': ['os']}`
  - For 'import os.path' inside a function the bound name is os. The mutant records 'os.path', so os does not count as bound in the function and is listed as a read of the module-level name.

### task336 (TCQ, 1 S)

- Mutant 3. `_TRIES = (ast.Try, getattr(ast, "XXTryStarXX", ast.Try))`
  - Description: "for a try statement that is the body, then each except handler, then else, then finally"
  - Reference: `[(6, 's')]`
  - Mutant: `[]`
  - On Python 3.11 or later a try statement with except* is parsed as ast.TryStar. The mutant no longer treats it as a try statement, so its handlers are not walked and a concatenation in a handler is not reported. The class S rests on reading 'try' in the description as covering the except* form.

### task337 (TCQ, 4 S)

- Mutant 4. `_RANDOM = {"random", "randint", "XXchoiceXX", "shuffle"}`
  - Description: "signal 'random' when a call's callee is the attribute random, randint, choice, or shuffle on the name random"
  - Reference: `[(2, 'test_x', 'random')]`
  - Mutant: `[]`
  - The mutant changes one entry of the table of flagged calls, so a call to random.choice in a test is not reported.
- Mutant 5. `_RANDOM = {"random", "randint", "choice", "XXshuffleXX"}`
  - Description: "signal 'random' when a call's callee is the attribute random, randint, choice, or shuffle on the name random"
  - Reference: `[(2, 'test_x', 'random')]`
  - Mutant: `[]`
  - The mutant changes one entry of the table of flagged calls, so a call to random.shuffle in a test is not reported.
- Mutant 11. `_CLOCK = {("time", "time"), ("datetime", "now"), ("XXdatetimeXX", "utcnow"), ("date", "today")}`
  - Description: "signal 'clock' when a call's callee is time.time, datetime.now, datetime.utcnow, or date.today"
  - Reference: `[(2, 'test_x', 'clock')]`
  - Mutant: `[]`
  - The mutant changes one entry of the table of flagged calls, so a call to datetime.utcnow in a test is not reported.
- Mutant 12. `_CLOCK = {("time", "time"), ("datetime", "now"), ("datetime", "XXutcnowXX"), ("date", "today")}`
  - Description: "signal 'clock' when a call's callee is time.time, datetime.now, datetime.utcnow, or date.today"
  - Reference: `[(2, 'test_x', 'clock')]`
  - Mutant: `[]`
  - The mutant changes one entry of the table of flagged calls, so a call to datetime.utcnow in a test is not reported.

### task339 (TCQ, 1 S)

- Mutant 4. `fromfile="expected", tofile="actual", lineterm="XXXX", n=3))`
  - Description: "with fromfile 'expected', tofile 'actual', lineterm '', and n=3"
  - Reference: `RAISED AssertionError: expected: 'a\\nc'\nactual: 'a\\nb'\n--- expected\n+++ actual\n@@ -1,2 +1,2 @@\n a\n-c\n+b`
  - Mutant: `RAISED AssertionError: expected: 'a\\nc'\nactual: 'a\\nb'\n--- expectedXXXX\n+++ actualXXXX\n@@ -1,2 +1,2 @@XXXX\n a\n-c\n+b`
  - The mutant changes the lineterm argument of difflib.unified_diff. The three header lines of the diff in the message then end in 'XXXX'.

### task341 (TCQ, 6 S)

- Mutant 8. `lines = [line.rstrip("XX \tXX") for line in text.split("\n")]`
  - Description: "trailing spaces and tabs are removed from every line, and the text ends with exactly one newline"
  - Reference: `False ['--- golden', '+++ actual', '@@ -1,2 +1,2 @@', '-a', '+aX', ' b']`
  - Mutant: `True []`
  - The mutant removes trailing 'X' characters from every line as well as spaces and tabs, so a text that differs from the golden file by an X at a line end is reported as matching.
- Mutant 14. `if cleaned == "XXXX" or cleaned.strip("\n") == "":`
  - Description: "trailing spaces and tabs are removed from every line, and the text ends with exactly one newline"
  - Reference: `False ['--- golden', '+++ actual', '@@ -0,0 +1 @@', '+XXXX']`
  - Mutant: `True []`
  - With the mutant the text 'XXXX' is normalized to the empty text, so it matches an empty golden file.
- Mutant 15. `if cleaned == "" or cleaned.strip("XX\nXX") == "":`
  - Description: "trailing spaces and tabs are removed from every line, and the text ends with exactly one newline"
  - Reference: `False ['--- golden', '+++ actual', '@@ -0,0 +1 @@', '+XX']`
  - Mutant: `True []`
  - With the mutant a text that holds only the letter X and newlines is normalized to the empty text, so it matches an empty golden file.
- Mutant 19. `return "XXXX"`
  - Description: "a text that is empty or holds only spaces, tabs, and newlines becomes empty"
  - Reference: `True True ''`
  - Mutant: `True True 'XXXX'`
  - With the mutant a text that holds only whitespace is normalized to 'XXXX' and not to the empty text, and that text is written to a new golden file.
- Mutant 20. `return cleaned.rstrip("XX\nXX") + "\n"`
  - Description: "trailing spaces and tabs are removed from every line, and the text ends with exactly one newline"
  - Reference: `True True 'endX\\n'`
  - Mutant: `True True 'end\\n'`
  - The mutant removes trailing 'X' characters at the end of the text as well as newlines, so a text that ends in X loses it in the golden file.
- Mutant 44. `fromfile="golden", tofile="actual", lineterm="XXXX"))`
  - Description: "diff holds the lines of difflib.unified_diff over the golden lines and the actual lines with fromfile 'golden', tofile 'actual', and lineterm ''"
  - Reference: `['--- golden', '+++ actual', '@@ -1 +1 @@', '-a', '+b']`
  - Mutant: `['--- goldenXXXX', '+++ actualXXXX', '@@ -1 +1 @@XXXX', '-a', '+b']`
  - The mutant changes the lineterm argument of difflib.unified_diff. The three header lines of the diff then end in 'XXXX'.

### task342 (TCQ, 1 S)

- Mutant 76. `elif isinstance(stmt, (ast.Try, getattr(ast, "XXTryStarXX", ast.Try))):`
  - Description: "a for, async for, while, or try statement adds 1 plus the nesting level"
  - Reference: `{'f': 4}`
  - Mutant: `{'f': 0}`
  - On Python 3.11 or later a try statement with except* is parsed as ast.TryStar. The mutant no longer treats it as a try statement, so the statement and its handlers add nothing to the score. The class S rests on reading 'try' in the description as covering the except* form.

### task350 (DBS, 2 S)

- Mutant 16. `return [r[0] for r in rows if not r[0].startswith("XXsqlite_XX")]`
  - Description: "inspects every user table (names from sqlite_master of type table, excluding names whose text starts with the prefix sqlite_"
  - Reference: `[{'table': 'XXsqlite_XXorders', 'column': 'user_id', 'referenced_table': 'users', 'referenced_column': 'id', 'orphan_rowids': [1]}]`
  - Mutant: `[]`
  - The mutant changes the prefix of the excluded table names from 'sqlite_' to 'XXsqlite_XX'. The internal tables of SQLite have no foreign keys, so including them changes nothing. A user table whose name starts with 'XXsqlite_XX' is skipped by the mutant, and its orphan row is not reported.
- Mutant 85. `if any(info.get(c) for c in entry["column"].split("XX,XX")):`
  - Description: "'null' raises ValueError without writing when any referencing column is declared NOT NULL"
  - Reference: `ValueError`
  - Mutant: `IntegrityError`
  - With the mutant the column names of a composite foreign key are not split, so the NOT NULL check finds no column. The update is then tried and SQLite raises IntegrityError, where the reference raises ValueError before any write.

### task351 (DBS, 5 S)

- Mutant 46. `self._conn.execute("XXROLLBACK TO SAVEPOINT summary_writeXX")`
  - Description: "on failure only this call's changes are undone and the caller's earlier uncommitted work is kept"
  - Reference: `IntegrityError\nsource rows 1 summary rows [('a', 1.5, 1)] in transaction True`
  - Mutant: `OperationalError\nsource rows 1 summary rows [] in transaction True`
  - The literal is the SQL text that rolls back to the savepoint when rebuild fails inside a transaction of the caller. With the mutant the text is not valid SQL, so the delete that rebuild already made is not undone and the summary stays empty.
- Mutant 62. `self._conn.execute("XXROLLBACK TO SAVEPOINT summary_writeXX")`
  - Description: "on failure only this call's changes are undone and the caller's earlier uncommitted work is kept"
  - Reference: `IntegrityError\nsource rows 1 summary rows [('a', 1.5, 1)] in transaction True`
  - Mutant: `OperationalError\nsource rows 2 summary rows [('a', 1.5, 1)] in transaction True`
  - The literal is the SQL text that rolls back to the savepoint when record fails inside a transaction of the caller. With the mutant the text is not valid SQL, so the source row that record already inserted is not undone.
- Mutant 76. `self._conn.execute("BEGIN" if started else "XXSAVEPOINT summary_writeXX")`
  - Description: "on success the savepoint is released and the transaction stays open for the caller to commit"
  - Reference: `True\nsource rows 0 summary rows [] in transaction True`
  - Mutant: `OperationalError\nsource rows 1 summary rows [('a', 1.5, 1)] in transaction True`
  - The literal is the SQL text that opens the savepoint of remove inside a transaction of the caller. With the mutant the text is not valid SQL, so remove raises sqlite3.OperationalError and removes nothing.
- Mutant 81. `self._conn.execute("XXRELEASE SAVEPOINT summary_writeXX")`
  - Description: "on success the savepoint is released and the transaction stays open for the caller to commit"
  - Reference: `True\nsource rows 0 summary rows [] in transaction True`
  - Mutant: `OperationalError\nsource rows 1 summary rows [('a', 1.5, 1)] in transaction True`
  - The literal is the SQL text that releases the savepoint when remove succeeds inside a transaction of the caller. With the mutant the text is not valid SQL, so the work of remove is rolled back and sqlite3.OperationalError is raised.
- Mutant 82. `self._conn.execute("XXROLLBACK TO SAVEPOINT summary_writeXX")`
  - Description: "on failure only this call's changes are undone and the caller's earlier uncommitted work is kept"
  - Reference: `IntegrityError\nsource rows 1 summary rows [('a', 1.5, 1)] in transaction True`
  - Mutant: `OperationalError\nsource rows 0 summary rows [('a', 1.5, 1)] in transaction True`
  - The literal is the SQL text that rolls back to the savepoint when remove fails inside a transaction of the caller. With the mutant the text is not valid SQL, so the delete of the source row is not undone.

### task358 (DBS, 1 S)

- Mutant 13. `self._conn.execute("XXRELEASE SAVEPOINT tree_writeXX")`
  - Description: "add, move, and delete commit when the connection had no open transaction when they were called"
  - Reference: `IntegrityError\nin transaction False nodes 0`
  - Mutant: `OperationalError\nin transaction True nodes 0`
  - The literal is the SQL text that releases the savepoint after the rollback when a write fails. With the mutant the text is not valid SQL. The changes are undone as before, but sqlite3.OperationalError replaces the original error and the commit that follows is not reached, so the connection is left inside an open transaction although it had none when add was called. The class S rests on reading the commit rule of the description as covering a failed call.

### task360 (CAT, 1 S)

- Mutant 2. `return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("XX=XX")`
  - Description: "base64url means base64.urlsafe_b64encode with trailing '=' removed"
  - Reference: `YWFX`
  - Mutant: `YWF`
  - The mutant strips trailing 'X' as well as '='. The base64url text of the value 'aaW' is 'YWFX', and the mutant returns 'YWF' as the first part of the cookie.

### task375 (WNT, 1 S)

- Mutant 13. `credentials = rest.lstrip("XX XX")`
  - Description: "credentials is the remainder after the run of spaces, unchanged"
  - Reference: `('bearer', 'Xabc')`
  - Mutant: `('bearer', 'abc')`
  - The mutant strips leading 'X' characters from the credentials as well as spaces, so credentials that start with X come back shortened.

### task380 (WNT, 1 S)

- Mutant 25. `if target == "XXXX" or any(ch.isspace() for ch in target):`
  - Description: "the request target must be non-empty and contain no whitespace characters (including tab)"
  - Reference: `RAISED ValueError: invalid request target: ''`
  - Mutant: `{'method': 'GET', 'target': '', 'version': 'HTTP/1.1'}`
  - With the mutant the check for an empty request target never fires for ''. A request line with a doubled space between method and version is then accepted with an empty target.

### task381 (WNT, 1 S)

- Mutant 29. `if pattern == "XX*XX" or pattern == origin:`
  - Description: "An origin matches a pattern when the pattern is '*'"
  - Reference: `{'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET', 'Access-Control-Allow-Headers': '', 'Access-Control-Max-Age': '600'} {'Access-Control-Allow-Origin': '*'}\n{'Access-Control-`
  - Mutant: `None {}\n{'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET', 'Access-Control-Allow-Headers': '', 'Access-Control-Max-Age': '600'}`
  - With the mutant the pattern '*' is no longer matched by the direct comparison. It still matches every non-empty origin through the wildcard branch, which needs a non-empty middle part. An empty origin string is then not matched, where the reference returns the headers. The class S rests on reading the rule for '*' as covering every origin string.

### task383 (WNT, 2 S)

- Mutant 105. `item = {"loc": loc.text or "XXXX"}`
  - Description: "with the keys 'loc', 'lastmod', 'changefreq', and 'priority' (priority converted with float) for the children that are present, with text unescaped by the parser"
  - Reference: `[{'loc': ''}]`
  - Mutant: `[{'loc': 'XXXX'}]`
  - For a loc element without text the mutant returns 'XXXX' where the reference returns the empty string. The description does not name the empty element. The class S rests on reading 'text' as the empty string for an element without text.
- Mutant 116. `item[name] = float(child.text) if name == "priority" else (child.text or "XXXX")`
  - Description: "with the keys 'loc', 'lastmod', 'changefreq', and 'priority' (priority converted with float) for the children that are present, with text unescaped by the parser"
  - Reference: `[{'loc': 'https://x/a', 'lastmod': ''}]`
  - Mutant: `[{'loc': 'https://x/a', 'lastmod': 'XXXX'}]`
  - For a lastmod or changefreq element without text the mutant returns 'XXXX' where the reference returns the empty string. The description does not name the empty element. The class S rests on reading 'text' as the empty string for an element without text.

### task384 (WNT, 1 S)

- Mutant 70. `elif segment == "XXXX":`
  - Description: "A segment written as '{name}' captures exactly one non-empty path segment as a str"
  - Reference: `None ('h', {'name': 'XXXX'})`
  - Mutant: `('h', {'name': ''}) None`
  - With the mutant a plain parameter accepts an empty path segment and rejects the segment 'XXXX'.

### task401 (FIO, 2 S)

- Mutant 46. `keep = os.path.join(root, *group[0].split("XX/XX"))`
  - Description: "with action 'hardlink' it replaces every duplicate beyond the first file of each group by a hard link to that first file (os.link after removing the duplicate) and returns the bytes reclaimed"
  - Reference: `4\n['aXX/XXk.txt', 'z.txt']`
  - Mutant: `FileNotFoundError\n['aXX/XXk.txt']`
  - The mutant splits the relative path of the first file of a group on the text 'XX/XX' and not on '/'. For most paths the joined path is the same file. When the path holds 'XX/XX', the mutant removes the duplicate and then fails to link it to a file that does not exist, so the duplicate is lost.
- Mutant 49. `path = os.path.join(root, *rel.split("XX/XX"))`
  - Description: "dedupe with action 'report' returns the number of bytes that would be reclaimed (the sum of the sizes of every duplicate beyond the first in each group) and changes nothing"
  - Reference: `4`
  - Mutant: `FileNotFoundError`
  - The mutant splits the relative path of a duplicate on the text 'XX/XX' and not on '/'. For most paths the joined path is the same file. When the path holds 'XX/XX', the mutant looks for a file that does not exist and raises FileNotFoundError, where the reference returns the number of bytes.

## Check subsample

`reading_c8_check40.csv` holds 40 mutants in shuffled order, with the diff and without the class, the description sentence and the reason. The class with the fewest mutants is N (42). The rule is to take all of them up to 15, so 15 of 42 were drawn at random, and 25 of the 192 mutants of the other classes were drawn at random (seed 20261123, set in the script). The two parts have different sampling fractions, so a result of the check has to be weighted back per part. The classes of these rows are in `reading_c8_check40_key.csv`. The column `checker_class` is empty until an author fills it. This is a check of a subsample by one person and not agreement between two raters.
