import threading

from src.solution import SingleFlight


def test_rule04_waiting_callers_receive_the_same_result_object():
    """Rule 4: and then receives the same result object"""
    sf = SingleFlight()
    started = threading.Event()
    release = threading.Event()
    payload = {"rows": [1, 2, 3]}
    produced = [payload]
    own_fn_ran = set()
    received = {}

    def slow():
        started.set()
        release.wait(timeout=20)
        return payload

    def later(name):
        def own():
            own_fn_ran.add(name)
            result = {"rows": [1, 2, 3]}
            produced.append(result)
            return result

        received[name] = sf.do("report", own)

    threads = [threading.Thread(target=lambda: sf.do("report", slow))]
    threads[0].start()
    started.wait(timeout=20)
    for name in ("w1", "w2", "w3"):
        threads.append(threading.Thread(target=later, args=(name,)))
        threads[-1].start()
    for t in threads[1:]:
        t.join(timeout=0.3)
    release.set()
    for t in threads:
        t.join(timeout=20)
    # A later caller that did not run its own fn took the result of a call in progress,
    # so it holds an object that one of the fn runs returned, not a copy of it.
    for name in ("w1", "w2", "w3"):
        if name in received and name not in own_fn_ran:
            assert any(received[name] is obj for obj in produced)


def test_rule09_in_flight_holds_the_key_of_the_running_call():
    """Rule 9: The property in_flight returns [...] the keys whose call is currently running"""
    sf = SingleFlight()
    seen = []

    def fn():
        seen.append(sf.in_flight)
        return "done"

    sf.do("report", fn)
    sf.do("export", fn)
    assert seen == [{"report"}, {"export"}]


def test_rule10_in_flight_is_a_new_set_on_every_read():
    """Rule 10: returns a new set"""
    sf = SingleFlight()
    first = sf.in_flight
    first.add("ghost")
    second = sf.in_flight
    assert second is not first
    assert second == set()
    seen = []

    def fn():
        mine = sf.in_flight
        mine.discard("job")
        seen.append(sf.in_flight)
        return 1

    sf.do("job", fn)
    assert seen == [{"job"}]


def test_rule14_forget_returns_none():
    """Rule 14: forget(key: str) -> None"""
    sf = SingleFlight()
    assert sf.forget("absent") is None
    returned = []

    def fn():
        returned.append(sf.forget("job"))
        return "x"

    sf.do("job", fn)
    assert returned == [None]


def test_rule15_do_after_forget_runs_fn_afresh():
    """Rule 15: removes key from the in-flight table [...] so a subsequent do(key, fn) runs fn afresh"""
    sf = SingleFlight()
    started = threading.Event()
    release = threading.Event()

    def slow():
        started.set()
        release.wait(timeout=3)
        return "earlier"

    worker = threading.Thread(target=lambda: sf.do("job", slow))
    worker.start()
    started.wait(timeout=20)
    sf.forget("job")
    fresh_runs = []

    def fresh():
        fresh_runs.append(1)
        return "fresh"

    got = sf.do("job", fresh)
    release.set()
    worker.join(timeout=20)
    assert fresh_runs == [1]
    assert got == "fresh"


def test_rule16_forget_leaves_the_earlier_callers_with_the_earlier_result():
    """Rule 16: without interrupting the running call [...] while the earlier callers still receive the earlier result"""
    sf = SingleFlight()
    started = threading.Event()
    release = threading.Event()
    slow_ran = []
    own_fn_ran = []
    received = {}

    def slow():
        slow_ran.append(1)
        started.set()
        release.wait(timeout=20)
        return "earlier"

    def own():
        own_fn_ran.append(1)
        return "own"

    def call(name, fn):
        received[name] = sf.do("job", fn)

    runner = threading.Thread(target=call, args=("runner", slow))
    runner.start()
    started.wait(timeout=20)
    waiter = threading.Thread(target=call, args=("waiter", own))
    waiter.start()
    waiter.join(timeout=2.0)
    sf.forget("job")
    release.set()
    runner.join(timeout=20)
    waiter.join(timeout=20)
    if slow_ran and "runner" in received:
        assert received["runner"] == "earlier"
    # A waiter that did not run its own fn had joined the earlier call before forget.
    if not own_fn_ran and "waiter" in received:
        assert received["waiter"] == "earlier"


def test_rule17_forgetting_an_unknown_key_does_nothing():
    """Rule 17: forgetting an unknown key does nothing"""
    sf = SingleFlight()
    sf.forget("never-started")
    sf.forget("")
    assert sf.do("job", lambda: "one") == "one"
    before = sf.stats
    sf.forget("other")
    sf.forget("job")
    assert sf.stats == before
    assert sf.in_flight == set()
