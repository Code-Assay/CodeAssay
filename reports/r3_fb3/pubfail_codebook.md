# Codebook for the classification of failing public tests (item 7)

Written before the classification. Tried on five tests of the sample (section 6). The five tests stay in the sample with their final class. Specification: `SPEC_added_analyses.md`, sections 6 and 11.

## 1. Unit

The unit is one test function of the public suite of one task that fails in all three reruns of at least one stored final program. Each such program passes the hidden suite in the stored grades. Parameter sets of one test function are one unit. The entry `<collection>` (the test file cannot be collected with the program) is also a unit.

## 2. Material read for each unit

1. The field `description` of `tasks/python/<task>/task.yaml`. Only this text counts as "the description". The title, the tests and the reference solution do not count.
2. The source of the public test function and of the fixtures and helpers it uses.
3. The file `tests_hidden/test_solution.py` of the task, in full.
4. The example program of the unit and its failure. The example program is the stored program that fails the unit in all three runs and has the fewest repeated failing tests (ties: smallest hash). `fb3_pubfail_exec.py --evidence` runs the hidden suite and the one public test on it and stores the output in `fb3_pubfail_evidence.csv`.
5. The first line of the failure message of every other program that fails the unit (`fb3_pubfail_messages.csv`), to see whether the programs break the same assertion.

## 3. The three questions

(a) Is the rule stated? The rule is the behavior that the broken assertion requires. It is stated when one or more sentences of the description give the expected result of that assertion without a guess. An example in the description counts as a statement of the result of that example. The answer is the quoted sentence, or "not stated". If the description allows two reasonable results and the test fixes one of them, the answer is "not stated", with a note.

(b) Does a hidden test check the same rule? A rule is the smallest part of the description that gives the expected result of the broken assertion: one condition and one result (for example "a port that is absent gives None"). A hidden test checks the same rule when one of its assertions uses an input that meets the same condition and checks the same result. A hidden test that calls the same function under another condition, or that meets the condition and asserts something else, does not check the rule. The answer names the hidden test, or "none". Since the example program passes the hidden suite, a named hidden test is one that the rule-breaking program passes. The evidence says in one phrase why it passes (other input, weaker assertion).

(c) Is the test deterministic? The answer is no when the outcome of the test for a fixed program can change between runs or machines: use of the clock or of sleeps with a tolerance, threads or processes whose order decides the result, order of a set or of a directory listing, the network, files outside the temporary directory of the test, the locale, the time zone, the length of the path of the temporary directory. The three reruns are evidence: a unit that fails in only one or two of three runs of some program is noted, and the answer is no if this holds for a notable part of its programs or if the source shows the dependence.

## 4. Classes and decision rules

The questions are applied in this order.

1. Class D. The answer to (c) is no, or the failure is the 180 second limit and the program would finish with more time. A program that does not return at all (endless loop, deadlock) is not class D for that reason alone. It is classified by the rule that it breaks, and the evidence says that the run ended at the limit.
2. Class C. Not D, and the answer to (a) is "not stated".
3. Class B. Not D, the rule is stated, and (b) names a hidden test.
4. Class A. Not D, the rule is stated, and (b) is "none".

Further rules.

- The class of a unit follows the assertion that the example program breaks. If the messages of the other programs show that most of the cells break another assertion of the same test, the class follows the assertion with the most cells, and the evidence names both.
- A program that fails a test before its assertions (an exception in the call, a missing name) is classified by the rule that the failing statement exercises. If the failing statement is the setup of the test and exercises nothing that the test is about, the rule of that statement is used.
- A test that requires a name, a signature, an attribute or a type that the description does not give is class C.
- A test that requires a certain exception type or message is class C unless the description names the type or the message.
- "Stated" is judged on the description alone. That the model was shown the first 80 lines of the public test file is not used.
- If in doubt between A and B, the class is B. If in doubt between C and a stated rule, the class is C. Both choices make class A smaller.

## 5. Record per unit

`pubfail_classes.csv` holds: task, test, stratum, cells, class, quote (the sentence of the description, or "not stated"), hidden test (name, or "none"), evidence (the broken assertion, the result of the example program, and for class B why the hidden test passes), basis. The basis is "executed" when the hidden suite and the public test were run on the example program for this classification and the broken assertion is taken from that output, and "read" when the class rests on reading alone.

## 6. Trial

The rules above were tried on five tests of the sample before the other 75 were read. One rule was changed in the trial: question (b) first said that a hidden test checks the same rule when one of its assertions "depends on the quoted sentence". Two of the five tests showed that one sentence can hold several rules, so the rule is now one condition with one result. No class of the five changed after this.

| Task | Test | Stratum | Class | Reason |
|---|---|---|---|---|
| task339 | test_absolute_and_relative_tolerance_boundaries | heavy | A | The description gives the signature `assert_close(a, b, rel=1e-9, abs=0.0)` and says that it "otherwise raises AssertionError". The programs raise TypeError (the parameter `abs` hides the built-in function that they call, or the parameter has another name). No hidden test calls `assert_close`. |
| task125 | test_bool_steps_raises | heavy | B | "a non-integer (for example 1.5, or a bool) or a negative value raises ValueError". The programs accept `True`. The hidden test `test_non_integer_steps_raises` checks the same rule with 1.5 only. |
| task092 | test_recursion_does_not_deadlock | heavy | A | "even when fn is recursive (it must not deadlock)". The programs do not return on a recursive function (all 75 runs of the 25 programs ended at the limit). No hidden test uses a recursive function. Not class D, since the program never returns. |
| task297 | test_add_returns_index_and_is_queryable | random | A | "add(start, end) -> int appends an interval, validates it, and returns its index". The example program returns the new index twice from `stab`. The only hidden call of `add` passes NaN and expects ValueError, which is another rule. |
| task072 | test_no_port | random | A | "port is an int, or None if absent." The programs return 80. The hidden tests check the port only for a URL that has one. |

Illustrations for the two classes without a trial case. Class C: a test expects `TypeError` for a string argument and the description names no exception for wrong types. Class D: a test asserts that a call returns within 0.5 seconds, or compares a list built from a set with a fixed order.

Examples per class taken from the finished classification are in `pubfail.md`.
