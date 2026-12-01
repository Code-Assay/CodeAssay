# Cross-verification of the v2 task set (2026-09-10)

Three independent reviews with distinct briefs re-checked the 201 released v2 tasks after the second rater adjudication. Each ran separately with no shared state; the author applied the findings and logged every change in `audit/v2/defect_log.csv` (stage `cross-verification`).

| Review | Scope | Outcome |
|---|---|---|
| Analyser | All 201 tasks: suites, public/hidden split, descriptions, test imports, manifest hashes, register, defect log, rater files, kappa rerun, timing | 603 suite runs pass; split exact; defect log complete; found 17 stale manifest hashes (regenerated), one report section the kappa script dropped (script fixed), and advisory notes |
| Critic | All 17 dissents and a stratified sample of 30 fixes, adversarial toward the author | 14 dissents hold; 3 withdrawn (task294 ring collisions are constructible, task290 bool indices, task211 repeated declarations) and fixed; six wording items settled |
| Domain expert | The 39 concurrency, database, and cryptography tasks whose reference solution was rewritten | No high-severity finding; eight medium findings fixed (two defect families that had been fixed in sibling tasks but not carried across: bare BEGIN/rollback inside a caller transaction, and int() of over-long digit strings; plus sqlite_ prefix matching, a leaked mutable value, NaN time claims); five advisory items applied |

After the fixes every changed task was re-validated and re-split, the manifest regenerated, and the consistency script rerun over the whole set. The task set is tagged `v2-tasks-final`. The three review reports and the consistency script are not part of this repository.

Final consistency run after all fixes (`final_consistency_run.md`): 0 suite failures over 603 suite runs, split exact, manifest and categories consistent, defect log complete. The remaining listed items are accepted as is: the double hyphen in task251 and task312 is literal content (a multipart delimiter and a table rule), task200's internal class names are the implementer's choice and not part of the described API, and task240's `_sessions` attribute is named in the description.
