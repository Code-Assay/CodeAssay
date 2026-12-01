import textwrap

import pytest

from src.solution import flaky_signals


def check(text):
    return flaky_signals(textwrap.dedent(text).lstrip("\n"))


def test_clean_test_has_no_signals():
    assert check("""
    def test_ok():
        assert 1 + 1 == 2
    """) == []


def test_random_without_seed_and_seed_after_use():
    assert check("""
    def test_r():
        random.randint(1, 2)
        random.seed(0)
        random.choice([1])
    """) == [(2, "test_r", "random")]


def test_non_test_functions_and_nested_defs_are_ignored():
    assert check("""
    def helper():
        time.sleep(1)
    def test_t():
        def inner():
            time.sleep(2)
        inner()
    """) == []


def test_methods_in_classes_are_qualified():
    assert check("""
    class TestK:
        def test_m(self):
            asyncio.sleep(0)
    """) == [(3, "TestK.test_m", "sleep")]


def test_multiple_signals_same_line_sorted_by_signal():
    assert check("""
    def test_s():
        x = time.time() + random.random(); time.sleep(0)
    """) == [(2, "test_s", "clock"), (2, "test_s", "random"), (2, "test_s", "sleep")]


def test_async_test_and_empty_module():
    assert check("""
    async def test_a():
        await asyncio.sleep(0)
    """) == [(2, "test_a", "sleep")]
    assert flaky_signals("") == []


def test_class_attributes_and_same_line_seed():
    source = (
        "import random\n"
        "class TestX:\n"
        "    limit = 3\n"
        "    def test_one(self):\n"
        "        random.seed(1); random.random()\n"
        "        random.choice([1])\n"
    )
    assert flaky_signals(source) == [(5, "TestX.test_one", "random")]


def test_calls_inside_lambdas_are_walked():
    source = "def test_b():\n    wait = lambda: time.sleep(1)\n    wait()\n"
    assert flaky_signals(source) == [(2, "test_b", "sleep")]
