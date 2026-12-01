# task289: Join Records on Key

## Description

Implement join(left: list[dict], right: list[dict], on: str, how: str = 'inner', suffixes: tuple[str, str] = ('_l', '_r')) -> list[dict]. Two rows match when both have the key field on and their values are equal; key values must be hashable, and an unhashable key value such as a list raises TypeError. how='inner' returns one merged dict per matching pair, including every pair when a key value repeats on either side; 'left' additionally keeps left rows with no match, with every right-only field set to None; 'right' is the mirror; 'outer' keeps unmatched rows from both sides. Rows that lack the key field never match; they are kept only by 'left', 'right', or 'outer' according to their side. Output order: left rows in input order, each followed by its matches in right input order (or the single unmatched row), then unmatched right rows in input order. In a merged dict the key appears once under on; a field name present in both rows other than the key is written twice with the suffixes appended (left value under name + suffixes[0], right value under name + suffixes[1]); other fields keep their names. Every output dict has the same keys in the same order: on first, then every field name that appears in any left row in first-appearance order, then every field name that appears in any right row in the same order, with None for a field the source row lacks. Unmatched rows carry the same suffixed names as matched rows when the name is shared across the two inputs (a name is shared when it appears in any left row and any right row), with None for the missing side. Errors: unknown how raises ValueError; suffixes that are equal raises ValueError; a row that is not a dict raises TypeError. Example: join([{'id': 1, 'v': 'a'}], [{'id': 1, 'v': 'b'}, {'id': 2, 'v': 'c'}], 'id', 'left') == [{'id': 1, 'v_l': 'a', 'v_r': 'b'}] and the same call with 'outer' adds {'id': 2, 'v_l': None, 'v_r': 'c'}.

## Reference solution (src/solution.py)

```python
HOWS = ("inner", "left", "right", "outer")


def _fields(rows: list, on: str) -> list:
    seen: dict = {}
    for row in rows:
        for name in row:
            if name != on:
                seen.setdefault(name, None)
    return list(seen)


def join(left: list, right: list, on: str, how: str = "inner", suffixes: tuple = ("_l", "_r")) -> list:
    if how not in HOWS:
        raise ValueError(f"unknown how: {how!r}")
    if suffixes[0] == suffixes[1]:
        raise ValueError("suffixes must differ")
    for row in list(left) + list(right):
        if not isinstance(row, dict):
            raise TypeError("rows must be dicts")
    lf, rf = _fields(left, on), _fields(right, on)
    shared = set(lf) & set(rf)

    def out_name(name: str, side: int) -> str:
        return name + suffixes[side] if name in shared else name

    def merged(lrow, rrow) -> dict:
        key_source = lrow if lrow is not None else rrow
        result = {on: key_source.get(on)}
        for name in lf:
            result[out_name(name, 0)] = lrow.get(name) if lrow is not None else None
        for name in rf:
            result[out_name(name, 1)] = rrow.get(name) if rrow is not None else None
        return result

    by_key: dict = {}
    for idx, row in enumerate(right):
        if on in row:
            by_key.setdefault(row[on], []).append(idx)
    matched_right = set()
    output = []
    for lrow in left:
        matches = by_key.get(lrow[on], []) if on in lrow else []
        if matches:
            for idx in matches:
                matched_right.add(idx)
                output.append(merged(lrow, right[idx]))
        elif how in ("left", "outer"):
            output.append(merged(lrow, None))
    if how in ("right", "outer"):
        for idx, rrow in enumerate(right):
            if idx not in matched_right:
                output.append(merged(None, rrow))
    return output
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import join

L = [{"id": 1, "v": "a"}]
R = [{"id": 1, "v": "b"}, {"id": 2, "v": "c"}]


def test_worked_example_left_and_outer():
    assert join(L, R, "id", "left") == [{"id": 1, "v_l": "a", "v_r": "b"}]
    assert join(L, R, "id", "outer") == [
        {"id": 1, "v_l": "a", "v_r": "b"},
        {"id": 2, "v_l": None, "v_r": "c"},
    ]


def test_inner_keeps_only_matches_and_non_shared_names():
    left = [{"id": 1, "name": "x"}, {"id": 3, "name": "z"}]
    right = [{"id": 1, "score": 9}]
    assert join(left, right, "id") == [{"id": 1, "name": "x", "score": 9}]


def test_unknown_how_raises_value_error():
    with pytest.raises(ValueError):
        join(L, R, "id", "cross")


def test_repeated_keys_produce_all_pairs_in_order():
    left = [{"id": 1, "a": 1}, {"id": 1, "a": 2}]
    right = [{"id": 1, "b": "p"}, {"id": 1, "b": "q"}]
    assert [(r["a"], r["b"]) for r in join(left, right, "id")] == [(1, "p"), (1, "q"), (2, "p"), (2, "q")]


def test_right_join_keeps_unmatched_right_rows_after_matches():
    left = [{"id": 2, "a": 1}]
    right = [{"id": 1, "b": "p"}, {"id": 2, "b": "q"}]
    assert join(left, right, "id", "right") == [{"id": 2, "a": 1, "b": "q"}, {"id": 1, "a": None, "b": "p"}]


def test_equal_suffixes_and_non_dict_rows_raise():
    with pytest.raises(ValueError):
        join(L, R, "id", suffixes=("_x", "_x"))
    with pytest.raises(TypeError):
        join([("id", 1)], R, "id")


def test_rows_missing_the_key_never_match_but_are_kept_by_outer():
    left = [{"v": "no-key"}, {"id": 1, "v": "a"}]
    right = [{"id": 1, "v": "b"}, {"v": "orphan"}]
    assert join(left, right, "id") == [{"id": 1, "v_l": "a", "v_r": "b"}]
    assert join(left, right, "id", "outer") == [
        {"id": None, "v_l": "no-key", "v_r": None},
        {"id": 1, "v_l": "a", "v_r": "b"},
        {"id": None, "v_l": None, "v_r": "orphan"},
    ]


def test_empty_inputs():
    assert join([], R, "id") == []
    assert join([], R, "id", "right") == [{"id": 1, "v": "b"}, {"id": 2, "v": "c"}]
    assert join(L, [], "id", "left") == [{"id": 1, "v": "a"}]


def test_custom_suffixes():
    assert join(L, R, "id", suffixes=("_left", "_right")) == [{"id": 1, "v_left": "a", "v_right": "b"}]


def test_left_row_without_match_has_none_for_right_only_fields():
    left = [{"id": 5, "a": 1}]
    right = [{"id": 6, "b": 2, "c": 3}]
    assert join(left, right, "id", "left") == [{"id": 5, "a": 1, "b": None, "c": None}]


def test_inputs_are_not_mutated():
    left = [{"id": 1, "v": "a"}]
    right = [{"id": 1, "v": "b"}]
    join(left, right, "id", "outer")
    assert left == [{"id": 1, "v": "a"}] and right == [{"id": 1, "v": "b"}]


def test_key_values_of_different_types_do_not_match():
    assert join([{"id": 1}], [{"id": "1"}], "id") == []


def test_unhashable_key_value_raises_type_error():
    with pytest.raises(TypeError):
        join([{"id": [1]}], [{"id": [1]}], "id")


def test_heterogeneous_rows_share_the_union_schema():
    left = [{"id": 1, "a": 1}, {"id": 2, "b": 2}]
    right = [{"id": 1, "c": 3}, {"id": 3, "a": 9}]
    assert join(left, right, "id") == [{"id": 1, "a_l": 1, "b": None, "c": 3, "a_r": None}]
    assert join(left, right, "id", "outer") == [
        {"id": 1, "a_l": 1, "b": None, "c": 3, "a_r": None},
        {"id": 2, "a_l": None, "b": 2, "c": None, "a_r": None},
        {"id": 3, "a_l": None, "b": None, "c": None, "a_r": 9},
    ]
    assert list(join(left, right, "id")[0]) == ["id", "a_l", "b", "c", "a_r"]
```
