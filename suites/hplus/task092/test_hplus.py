from src.solution import memoize


def test_rule02_positional_arguments_are_part_of_the_key():
    """Rule 2: keyed by the call's positional"""
    calls = []

    @memoize
    def power(base, exponent):
        calls.append((base, exponent))
        return base ** exponent

    assert power(2, 5) == 32
    assert power(3, 5) == 243
    assert power(2, 6) == 64
    assert len(calls) == 3

    @memoize
    def shout(word):
        return word.upper()

    assert shout("ab") == "AB"
    assert shout("cd") == "CD"


def test_rule05_recursive_function_runs_once_per_argument_set():
    """Rule 5: and even when fn is recursive (it must not deadlock)"""
    calls = []

    @memoize
    def triangle(n):
        calls.append(n)
        return 0 if n == 0 else n + triangle(n - 1)

    assert triangle(6) == 21
    assert sorted(calls) == [0, 1, 2, 3, 4, 5, 6]

    grid_calls = []

    @memoize
    def paths(rows, cols):
        grid_calls.append((rows, cols))
        if rows == 0 or cols == 0:
            return 1
        return paths(rows - 1, cols) + paths(rows, cols - 1)

    assert paths(4, 4) == 70
    assert len(grid_calls) == len(set(grid_calls))


def test_rule07_worked_example():
    """Rule 7: Example: @memoize def fib(n): return n if n < 2 else fib(n-1)+fib(n-2) — fib(30) returns 832040 without recomputing sub-results."""
    calls = []

    @memoize
    def fib(n):
        calls.append(n)
        return n if n < 2 else fib(n - 1) + fib(n - 2)

    assert fib(30) == 832040
    assert sorted(calls) == list(range(31))
