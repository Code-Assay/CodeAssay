# Analyser report (v2 released tasks)

Checked 201 gated tasks in <repository>. Hard violations found: 9 (suite failures 0, split 0, yaml 2, unmentioned names 1, imports 0, single-underscore attribute access 6, manifest/categories/dirs 0, defect log 0, kappa ok). Dunder attribute access in tests (6) and slow suites (0) are listed for information. Total suite wall time 100.7 s.

## 1. Suites pass and public/hidden split

Released tasks checked: 201
- tests failing: 0: none
- tests_public failing: 0: none
- tests_hidden failing: 0: none
- split (public + hidden != tests top-level test functions): 0: none
- fewer than 2 tests in public or hidden: 0: none
- tasks with class-level test methods (not counted as top-level): 0: none
- duplicate top-level test names in tests/: 0: none

## 2. task.yaml

- yaml load / title / description problems: 0: none
- description contains em dash: 0: none
- description contains '--': 2: task251, task312
- public top-level names in src/solution.py not mentioned in description: 1 tasks: task200: ['Widget', 'Button', 'Checkbox', 'LightFactory', 'DarkFactory']

## 3. Test imports and private access

- solution imports not from src.solution (or non-stdlib/pytest modules): 0: none
- private/star names imported from src.solution: 0: none
- '._name' attribute access in test code (single underscore): 6: task240/tests:100 ._sessions, task240/tests:44 ._sessions, task240/tests:53 ._sessions, task240/tests_hidden:38 ._sessions, task240/tests_public:29 ._sessions, task240/tests_public:57 ._sessions
- '.__name' dunder attribute access in test code: 6: task279/tests:76 .__mro__, task279/tests_hidden:44 .__mro__, task284/tests:92 .__mro__, task284/tests_public:44 .__mro__, task321/tests:60 .__dict__, task321/tests_hidden:51 .__dict__

## 4. Manifest, categories, directories

- manifest entries: 201; file sets per entry: {('src/solution.py', 'task.yaml', 'tests/test_solution.py'): 201}
- sha256 mismatches: 0: none
- gated tasks missing from manifest: 0: none; manifest entries not gated: 0: none
- categories_v2 != register category: 0: none; categories entries not gated: 0: none
- gated tasks: 201; v2 task directories (id >= 200): 201; dropped: 14
- dropped tasks with a directory: 0: none
- directories not gated: 0: none; gated without directory: 0: none

## 5. defect_log.csv

- header: ['date', 'task_id', 'found_by', 'stage', 'description', 'resolution', 'resolved_by']; data rows: 369; stage counts: {'mutation': 202, 'coverage': 1, 'gate': 2, 'G5': 1, 'G3': 3, 'pilot': 1, 'second rater': 135, 'category': 2, 'cross-verification': 22}
- rows without exactly 7 fields: 0: none
- 'second rater' rows: 135 over 135 task ids; task ids not released: 0: none
- workbook B rows: 201 (not gated: none); flagged by B: 135 (135 released)
- flagged released tasks without exactly one 'second rater' row: 0: none
- 'second rater' rows for tasks B did not flag: 0: none

## 6. Kappa rerun

- v2_kappa.py rc=0; stderr tail: ''
- agreement.md category raw agreement: 199/201 (expected 199/201) -> OK
- agreement.md changed by the rerun: False

## 7. Timing (tests/ suite, wall time per pytest subprocess)

- total wall time of all 201 suites: 100.7 s; mean 0.50 s; max 1.69 s (task321)
- suites over 3 s: 0: none
