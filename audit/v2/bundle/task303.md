# task303: Line Diff

## Description

Implement line_diff(old: list[str], new: list[str]) -> list[str], diff_stats(old: list[str], new: list[str]) -> tuple[int, int, int], and apply_diff(old: list[str], diff: list[str]) -> list[str]. line_diff computes a longest common subsequence of the two line lists with dynamic programming and returns one entry per line, each prefixed by two characters: ' ' for a line in the common subsequence, '- ' for a line only in old, '+ ' for a line only in new. The entries follow both inputs top to bottom, and where a deletion and an insertion fall at the same point every '- ' line comes before the '+ ' lines. When more than one longest common subsequence exists, the choice is fixed by this rule: the diff is produced by walking forward from the start of both lists over a suffix-length table; a matching pair of lines is always taken; otherwise the next old line is emitted as '- ' when skipping it keeps a common subsequence at least as long as skipping the next new line would, and the next new line is emitted as '+ ' only when skipping it is strictly better; so on a tie the deletion comes first, which keeps every '- ' line before the '+ ' lines at the same point (for old ['a', 'b'] and new ['b', 'a'] the result is ['- a', ' b', '+ a']). diff_stats returns (unchanged, removed, added) counts. apply_diff rebuilds new from old and a diff and raises ValueError when a ' ' or '- ' entry does not match the next old line, when an entry has an unknown prefix, or when old lines remain unconsumed. Both inputs of every function must be lists of str (TypeError otherwise), including the diff given to apply_diff. Example: line_diff(['a', 'b', 'c'], ['a', 'c', 'd']) == [' a', '- b', ' c', '+ d'], diff_stats gives (2, 1, 1), and apply_diff(['a', 'b', 'c'], that diff) == ['a', 'c', 'd'].

## Reference solution (src/solution.py)

```python
def _check(lines) -> None:
    if not isinstance(lines, list) or any(not isinstance(line, str) for line in lines):
        raise TypeError("inputs must be lists of str")


def line_diff(old: list, new: list) -> list:
    _check(old)
    _check(new)
    n, m = len(old), len(new)
    table = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if old[i] == new[j]:
                table[i][j] = table[i + 1][j + 1] + 1
            else:
                table[i][j] = max(table[i + 1][j], table[i][j + 1])
    out = []
    i = j = 0
    while i < n and j < m:
        if old[i] == new[j]:
            out.append("  " + old[i])
            i += 1
            j += 1
        elif table[i + 1][j] >= table[i][j + 1]:
            out.append("- " + old[i])
            i += 1
        else:
            out.append("+ " + new[j])
            j += 1
    out.extend("- " + line for line in old[i:])
    out.extend("+ " + line for line in new[j:])
    return out


def diff_stats(old: list, new: list) -> tuple:
    diff = line_diff(old, new)
    return (sum(1 for d in diff if d.startswith("  ")),
            sum(1 for d in diff if d.startswith("- ")),
            sum(1 for d in diff if d.startswith("+ ")))


def apply_diff(old: list, diff: list) -> list:
    _check(old)
    _check(diff)
    result = []
    i = 0
    for entry in diff:
        if not isinstance(entry, str) or len(entry) < 2:
            raise ValueError("malformed diff entry")
        prefix, line = entry[:2], entry[2:]
        if prefix in ("  ", "- "):
            if i >= len(old) or old[i] != line:
                raise ValueError(f"diff does not match old at line {i}")
            i += 1
            if prefix == "  ":
                result.append(line)
        elif prefix == "+ ":
            result.append(line)
        else:
            raise ValueError(f"unknown prefix {prefix!r}")
    if i != len(old):
        raise ValueError("old lines remain unconsumed")
    return result
```

## Full test suite (tests/test_solution.py)

```python
import random

import pytest

from src.solution import apply_diff, diff_stats, line_diff


def test_worked_example():
    diff = line_diff(["a", "b", "c"], ["a", "c", "d"])
    assert diff == ["  a", "- b", "  c", "+ d"]
    assert diff_stats(["a", "b", "c"], ["a", "c", "d"]) == (2, 1, 1)
    assert apply_diff(["a", "b", "c"], diff) == ["a", "c", "d"]


def test_identical_and_disjoint_inputs():
    assert line_diff(["x", "y"], ["x", "y"]) == ["  x", "  y"]
    assert line_diff(["x"], ["y"]) == ["- x", "+ y"]


def test_non_list_or_non_str_raise_type_error():
    with pytest.raises(TypeError):
        line_diff("abc", ["a"])
    with pytest.raises(TypeError):
        line_diff(["a"], [1])


def test_deletions_precede_insertions_at_same_point():
    assert line_diff(["a", "b", "c"], ["a", "x", "y", "c"]) == ["  a", "- b", "+ x", "+ y", "  c"]


def test_empty_inputs():
    assert line_diff([], []) == []
    assert line_diff([], ["n"]) == ["+ n"]
    assert line_diff(["o"], []) == ["- o"]
    assert apply_diff([], ["+ n"]) == ["n"]


def test_apply_diff_rejects_mismatch_unknown_prefix_and_leftover():
    with pytest.raises(ValueError):
        apply_diff(["a"], ["  b"])
    with pytest.raises(ValueError):
        apply_diff(["a"], ["? a"])
    with pytest.raises(ValueError):
        apply_diff(["a", "b"], ["  a"])


def test_apply_diff_round_trip_on_random_inputs():
    rng = random.Random(3)
    for _ in range(100):
        old = [rng.choice("abcd") for _ in range(rng.randint(0, 12))]
        new = [rng.choice("abcd") for _ in range(rng.randint(0, 12))]
        diff = line_diff(old, new)
        assert apply_diff(old, diff) == new
        unchanged, removed, added = diff_stats(old, new)
        assert unchanged + removed == len(old) and unchanged + added == len(new)


def test_common_subsequence_length_is_maximal():
    def lcs_len(a, b):
        table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
        for i in range(len(a)):
            for j in range(len(b)):
                table[i + 1][j + 1] = table[i][j] + 1 if a[i] == b[j] else max(table[i][j + 1], table[i + 1][j])
        return table[len(a)][len(b)]

    rng = random.Random(4)
    for _ in range(50):
        old = [rng.choice("ab") for _ in range(rng.randint(0, 10))]
        new = [rng.choice("ab") for _ in range(rng.randint(0, 10))]
        assert diff_stats(old, new)[0] == lcs_len(old, new)


def test_tie_break_prefers_earliest_old_lines():
    assert line_diff(["a", "b", "a"], ["a"]) == ["  a", "- b", "- a"]
    assert line_diff(["b", "a", "b"], ["b"]) == ["  b", "- a", "- b"]


def test_duplicate_lines_are_matched_positionally():
    assert line_diff(["x", "x"], ["x"]) == ["  x", "- x"]
    assert line_diff(["x"], ["x", "x"]) == ["  x", "+ x"]


def test_lines_may_contain_leading_spaces_and_be_empty():
    diff = line_diff(["  indented", ""], ["  indented", "", "tail"])
    assert diff == ["    indented", "  ", "+ tail"]
    assert apply_diff(["  indented", ""], diff) == ["  indented", "", "tail"]


def test_malformed_short_entry_raises_value_error():
    with pytest.raises(ValueError):
        apply_diff([], ["+"])


def test_apply_diff_rejects_context_entry_past_end_of_old():
    with pytest.raises(ValueError):
        apply_diff(["a"], ["  a", "- b"])
    with pytest.raises(ValueError):
        apply_diff([], ["  a"])


def test_tie_between_two_single_line_subsequences_deletes_first():
    assert line_diff(["a", "b"], ["b", "a"]) == ["- a", "  b", "+ a"]
    assert apply_diff(["a", "b"], ["- a", "  b", "+ a"]) == ["b", "a"]


def test_apply_diff_requires_a_list_of_str():
    with pytest.raises(TypeError):
        apply_diff(["a"], "  a")
    with pytest.raises(TypeError):
        apply_diff(["a"], ["  a", 3])
```
