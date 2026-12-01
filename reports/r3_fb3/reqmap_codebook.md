# Codebook for the requirement mapping

Written on 2026-11-23, after the sample was drawn and before the main pass. The two definitions it starts from were fixed before any task was read: a rule is a single checkable statement of behavior in the description, and a test checks a rule if it would fail for an implementation that breaks this rule and nothing else. They were tried on three tasks of the sample (task291, task026, task269: the first v2 task, the first v1 task and the sixteenth v2 task in the printed order of the sample). The text below was written after that trial, and section 6 lists what the trial added to the two definitions. The three tasks stay in the sample with the marks they have under this text. The codebook was not changed during the main pass.

The sample is printed by `python3 scripts/ext/fb3_reqmap.py sample`. It was drawn from the two category files alone, before any description, solution or test of a task was opened.

## 1. Unit

The unit is one rule of the task description (the `description` field of `task.yaml`). A rule is a single statement of behavior that can be checked from outside and that an implementation could ignore on its own. In other words, there is an input on which an implementation that ignores this statement, and follows every other statement, returns or does something else than the description says.

Kinds of statements that are rules:

- a returned value or the type of the returned value
- an ordering, and each stated qualifier of it (case, direction, tie-break)
- a boundary (inclusive or exclusive, a stated limit, a stated special value such as 0 or None)
- an error condition together with its exception type
- a format (a separator, a suffix, a number of digits, a fixed string)
- a state change (what a later call sees)
- a stated time limit or complexity bound, with the sizes the description gives

How statements are split:

1. One rule per statement that can be ignored on its own. A qualifier that changes the result for some input is its own rule ("sorted by name" is one rule, "case-insensitive" is a second one, "ties broken by the exact name" is a third one).
2. Alternatives with different stated outcomes are separate rules (the format for theme A and the format for theme B, the value for None and the value for 0).
3. Several input classes that the description names and that lead to the same outcome are separate rules (a non-integer index, a bool index, an index out of range, all with IndexError). A numeric range such as "0 .. size-1" is one rule and is not split into its two ends.
4. A statement that applies to several functions or methods ("every index argument") is one rule. It is marked as checked if a test checks it for at least one of them. The note names what is left out when the reader sees it.
5. A statement that repeats another rule, or follows from other rules without adding a case, is not a rule of its own ("so elements never go below zero"). It is named in the note of the rule it belongs to.
6. An implementation instruction counts only through the observable consequence that the description states with it (a stated exactness, a stated time limit). The quote then holds both.
7. The worked example (the text after "Example:" or the like) is one rule of kind `example`, however many calls it has. If a description has no example, there is no such rule. All other rules have kind `behavior`.

Not rules:

- the name and the parameter list of a function or class as such (a wrong name breaks every test, which says nothing about a rule). A default value counts only if the prose says what the default means.
- general advice, implementation hints without a stated observable consequence, and reasons ("because", "so that").
- statements about the tests that have no content for the program ("the tests use a fake clock"), unless they fix an interface the program must offer.

The quote is a short piece of the description, copied without changes. Text left out inside a quote is shown as `[...]`.

## 2. Marks

Each rule gets two marks, one for the hidden suite (`tests_hidden/test_solution.py`) and one for the public suite (`tests_public/test_solution.py`).

- A suite checks a rule (`yes`) if at least one of its test functions fails for an implementation that breaks this rule and nothing else.
- Otherwise the mark is `no`.

From the two marks follow the three classes of the report: checked by a hidden test (hidden `yes`, whatever the public mark), checked by a public test only (hidden `no`, public `yes`), checked by no test (both `no`).

For the worked example the rule is "the calls of the example return what the example states". A suite checks it if a test makes the calls of the example with the same arguments and asserts at least one of the stated results. A test that reaches the same expected value from other arguments does not count.

## 3. Variants and execution

"An implementation that breaks this rule and nothing else" is made concrete as one variant of the reference solution per rule. The variant is chosen by these rules, in this order:

1. Ignore the statement: delete the check, drop the qualifier, leave the default behavior of the language in place.
2. If the result of step 1 behaves like the reference on every input (for example because Python raises the stated exception without the check), replace the stated outcome by another one (another exception type, another fixed string).
3. If a statement can be ignored in more than one way, take the reading that the wording excludes most directly (for "inclusive" the exclusive reading, for "at most d" the reading "at most d + 1"). The note says what the variant does when this is not plain from the quote.
4. The variant must leave the other rules of the list intact as far as the code allows. If a variant breaks a second rule by necessity, the note says so.
5. For a rule marked "public only" or "none", the note names an input on which the variant and the reference differ, so that the mark cannot rest on a variant that is equal to the reference.

Each variant is a text replacement in a copy of `src/solution.py`, stored with the rule in `reports/r3_fb3/fb3_reqmap_tasks/taskNNN.txt`. `scripts/ext/fb3_reqmap_exec.py` applies it in a temporary directory outside the repository and runs both suites without a stop at the first failure (PYTHONHASHSEED=0, 180 s limit per suite). The reference solution must pass both suites first.

- Basis `executed`: the marks are what the run gave. Hidden is `yes` if at least one hidden test failed on the variant, and the same for public. The test names in the CSV are the tests that failed.
- Basis `read`: no variant was run. The marks and the test names are those of the reader. This is used for the worked example when it cannot be broken alone by a small wrapper, for time limits whose variant would run for minutes, and for rules that have no clean variant.

The reader writes a mark for every rule before the run (`read:` line of the record). For executed rules the run decides, and the mark of the reader is kept in `fb3_reqmap_exec.csv` so that the agreement between reading and execution can be counted.

A test that fails on a variant for a reason that has nothing to do with the rule (for example a time limit missed on a loaded machine) must not decide a mark. The final run executes one task after the other on an otherwise idle interpreter, and every "hidden yes" that rests on a single failing test with a time limit is looked at.

## 4. What the marks do not say

- One variant per rule. A suite that catches the chosen variant may miss another way of breaking the same rule. The share of rules "checked by a hidden test" is therefore a count of rules that the hidden suite checks in at least one way, not a count of rules that it checks fully. Where the reader saw a stated part of a rule that no hidden test exercises, the note holds the word `partial:`. These notes are by reading alone and are not complete.
- A mark `none` means that no test of either suite failed on the variant. It does not mean that the rule cannot be tested.
- The list of rules is the work of one reader. Another reader may split a sentence into more or fewer rules. The check sheet `reqmap_check.csv` lets an author mark a random part of the rules without seeing these marks.

## 5. Record format

One file per task, `reports/r3_fb3/fb3_reqmap_tasks/taskNNN.txt`, with one block per rule: number, kind, quote, the mark of the reader, the tests the reader names, an optional note, and the variant as find and replace text. The format is described at the top of `scripts/ext/fb3_reqmap_exec.py`.

## 6. Changes after the trial on three tasks

The first reading of the three tasks took one rule per clause of the description and "the check is removed" as the only variant. This led to four additions. The three tasks were then mapped under the final text.

1. Qualifiers became rules of their own (section 1, item 1). In task269 the clause "sorted by name.lower() with ties broken by the exact name" holds three statements. Every test passes for a variant that sorts by the exact name, so one rule for the whole clause would have hidden that the case rule is not tested.
2. Named input classes became separate rules, and a numeric range stayed one rule (section 1, item 3). In task291 the clause on index arguments names a non-integer, a bool and a range.
3. Step 2 of section 3 was added. In task269 the variant without the check for a missing root still raises FileNotFoundError, because `os.scandir` raises it. In task291 the variant without the range check still raises IndexError for an index equal to the size, because the list raises it, and differs from the reference only for negative indexes. The first case needed step 2. The second did not, since the variant of step 1 differs from the reference, and its mark (public only) stands.
4. Item 5 of section 3 was added (an input on which the variant differs), after one rule of task269 was found for which this machine cannot build such an input (two file names that differ only in case). That rule keeps the mark `none` with a note.

In the trial the mark of the reader and the run differed for one of 46 executed rules (task291, rule 15, the case described in item 3).
