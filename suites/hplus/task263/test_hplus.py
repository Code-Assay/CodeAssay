import threading

from src.solution import Observable


def test_rule02_version_cannot_be_assigned():
    """Rule 2: version is a read-only [...] property"""
    obs = Observable("x")
    obs.set("y")
    try:
        obs.version = 40
    except Exception:
        pass
    assert obs.version == 1


def test_rule03_version_is_an_int():
    """Rule 3: int property"""
    obs = Observable("x")
    assert isinstance(obs.version, int)
    obs.set("y")
    assert isinstance(obs.version, int)


def test_rule05_set_returns_none():
    """Rule 5: set(value: Any) -> None"""
    obs = Observable("a")
    assert obs.set("b") is None
    assert obs.set("b") is None


def test_rule06_equal_value_that_is_another_object_changes_nothing():
    """Rule 6: compares value with the current value using =="""
    obs = Observable([1, 2, 3])
    seen = []
    obs.watch(lambda old, new: seen.append((old, new)))
    obs.set([1, 2, 3])
    obs.set(list(range(1, 4)))
    assert obs.version == 0
    assert seen == []
    other = Observable({"k": 1})
    other.set({"k": 1})
    assert other.version == 0


def test_rule10_one_set_wakes_every_blocked_wait_for():
    """Rule 10: every waiting wait_for call is woken"""
    obs = Observable(0)
    checked = [threading.Event(), threading.Event()]
    outcome = [None, None]

    def waiter(i):
        def predicate(value):
            checked[i].set()
            return value == 7

        outcome[i] = obs.wait_for(predicate)

    threads = [threading.Thread(target=waiter, args=(i,), daemon=True) for i in range(2)]
    for t in threads:
        t.start()
    for event in checked:
        event.wait(10)
    obs.set(7)
    for t in threads:
        t.join(10)
    assert outcome == [True, True]


def test_rule22_waiter_goes_on_waiting_after_a_change_that_does_not_match():
    """Rule 22: and again after every change"""
    obs = Observable("start")
    checked = {"start": threading.Event(), "other": threading.Event()}
    outcome = []

    def predicate(value):
        if value in checked:
            checked[value].set()
        return value == "goal"

    waiter = threading.Thread(target=lambda: outcome.append(obs.wait_for(predicate)), daemon=True)
    waiter.start()
    checked["start"].wait(10)
    obs.set("other")
    checked["other"].wait(10)
    obs.set("goal")
    waiter.join(10)
    assert outcome == [True]


def test_rule24_wait_for_without_timeout_is_still_waiting_after_a_while():
    """Rule 24: timeout None waits without limit"""
    obs = Observable(0)
    returned = threading.Event()

    def waiter():
        obs.wait_for(lambda value: value == "release")
        returned.set()

    t = threading.Thread(target=waiter, daemon=True)
    t.start()
    assert returned.wait(0.5) is False
    obs.set("release")
    t.join(10)


def test_rule27_callback_calls_set_on_the_same_observable():
    """Rule 27: A callback may itself call set on the same observable"""
    obs = Observable("idle")

    def escalate(old, new):
        if new == "warn":
            obs.set("alarm")

    obs.watch(escalate)
    obs.set("warn")
    assert obs.get() == "alarm"
    assert obs.version == 2


def test_rule28_nested_set_and_its_callbacks_finish_before_the_outer_callback_goes_on():
    """Rule 28: that nested set completes, including its callbacks, before the outer callback continues"""
    obs = Observable("a")
    log = []

    def first(old, new):
        log.append(("first starts", old, new))
        if new == "b":
            obs.set("c")
        log.append(("first ends", old, new))

    def second(old, new):
        log.append(("second", old, new))

    obs.watch(first)
    obs.watch(second)
    obs.set("b")
    outer_goes_on = log.index(("first ends", "a", "b"))
    assert log.index(("first ends", "b", "c")) < outer_goes_on
    assert log.index(("second", "b", "c")) < outer_goes_on
