import threading

from src.solution import Once


def test_rule02_second_thread_does_not_run_its_fn_while_first_fn_is_running():
    """Rule 2: across all threads"""
    o = Once()
    ran = []
    first_started = threading.Event()
    release_first = threading.Event()
    second_ran = threading.Event()

    def first():
        ran.append("first")
        first_started.set()
        release_first.wait(30)
        return "from first"

    def second():
        ran.append("second")
        second_ran.set()
        return "from second"

    thread_a = threading.Thread(target=o.do, args=(first,), daemon=True)
    thread_a.start()
    assert first_started.wait(30)
    thread_b = threading.Thread(target=o.do, args=(second,), daemon=True)
    thread_b.start()
    # Fixed short wait: a program that follows the rule never runs the second fn,
    # so it cannot fail through this wait.
    second_ran.wait(0.5)
    release_first.set()
    thread_a.join(30)
    thread_b.join(30)
    assert ran == ["first"]
