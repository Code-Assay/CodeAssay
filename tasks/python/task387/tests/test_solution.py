import pytest

from src.solution import Scheduler


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


def test_example_from_description():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    calls = []
    assert scheduler.every(10, lambda: calls.append("f")) == 1
    clock.now = 25
    assert scheduler.run_pending() == [1]
    assert calls == ["f"]
    assert scheduler.next_run_at() == 20


def test_once_job_runs_once_and_is_removed():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    calls = []
    job = scheduler.once(5, lambda: calls.append("o"))
    assert job == 1
    assert scheduler.next_run_at() == 5
    clock.now = 5
    assert scheduler.run_pending() == [1]
    assert scheduler.run_pending() == []
    assert calls == ["o"]
    assert scheduler.next_run_at() is None
    assert scheduler.cancel(1) is False


def test_invalid_interval_and_delay_raise_value_error():
    scheduler = Scheduler(FakeClock(0))
    for bad in (0, -1, True, "5", None):
        with pytest.raises(ValueError):
            scheduler.every(bad, lambda: None)
    for bad in (-1, -0.5, True, "0", None):
        with pytest.raises(ValueError):
            scheduler.once(bad, lambda: None)
    assert scheduler.once(0, lambda: None) == 1
    assert scheduler.every(0.5, lambda: None) == 2


def test_non_callable_fn_raises_type_error():
    scheduler = Scheduler(FakeClock(0))
    with pytest.raises(TypeError):
        scheduler.every(1, 5)
    with pytest.raises(TypeError):
        scheduler.once(1, "fn")
    assert scheduler.next_run_at() is None


def test_due_order_then_registration_order():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    log = []
    scheduler.every(5, lambda: log.append("a"))
    scheduler.once(3, lambda: log.append("b"))
    scheduler.once(5, lambda: log.append("c"))
    clock.now = 5
    assert scheduler.run_pending() == [2, 1, 3]
    assert log == ["b", "a", "c"]
    assert scheduler.next_run_at() == 10


def test_cancel_removes_job_and_reports_flag():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    log = []
    first = scheduler.every(1, lambda: log.append(1))
    second = scheduler.every(2, lambda: log.append(2))
    assert scheduler.cancel(first) is True
    assert scheduler.cancel(first) is False
    assert scheduler.cancel(99) is False
    clock.now = 2
    assert scheduler.run_pending() == [second]
    assert log == [2]


def test_failing_job_is_removed_and_recorded():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    log = []

    def boom():
        raise ValueError("bad")

    scheduler.every(1, boom)
    scheduler.every(1, lambda: log.append("ok"))
    clock.now = 1
    assert scheduler.run_pending() == [1, 2]
    assert log == ["ok"]
    assert len(scheduler.errors) == 1
    assert scheduler.errors[0][0] == 1
    assert isinstance(scheduler.errors[0][1], ValueError)
    assert str(scheduler.errors[0][1]) == "bad"
    clock.now = 2
    assert scheduler.run_pending() == [2]
    assert scheduler.next_run_at() == 3


def test_late_periodic_job_catches_up_one_interval_per_call():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    count = []
    scheduler.every(10, lambda: count.append(1))
    clock.now = 45
    assert scheduler.run_pending() == [1]
    assert scheduler.next_run_at() == 20
    assert scheduler.run_pending() == [1]
    assert scheduler.run_pending() == [1]
    assert scheduler.run_pending() == [1]
    assert scheduler.next_run_at() == 50
    assert scheduler.run_pending() == []
    assert len(count) == 4


def test_next_run_at_is_minimum_due_time():
    clock = FakeClock(100)
    scheduler = Scheduler(clock)
    assert scheduler.next_run_at() is None
    scheduler.every(30, lambda: None)
    scheduler.once(7, lambda: None)
    scheduler.every(15, lambda: None)
    assert scheduler.next_run_at() == 107
    scheduler.cancel(2)
    assert scheduler.next_run_at() == 115


def test_periodic_job_is_not_due_before_first_interval():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    scheduler.every(10, lambda: None)
    clock.now = 9
    assert scheduler.run_pending() == []
    clock.now = 10
    assert scheduler.run_pending() == [1]
    assert scheduler.next_run_at() == 20


def test_once_with_zero_delay_runs_immediately():
    clock = FakeClock(3.5)
    scheduler = Scheduler(clock)
    log = []
    scheduler.once(0, lambda: log.append("now"))
    assert scheduler.next_run_at() == 3.5
    assert scheduler.run_pending() == [1]
    assert log == ["now"]
    assert scheduler.next_run_at() is None


def test_two_periodic_jobs_over_several_ticks():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    scheduler.every(2, lambda: None)
    scheduler.every(3, lambda: None)
    results = []
    for tick in range(1, 7):
        clock.now = tick
        results.append(scheduler.run_pending())
    assert results == [[], [1], [2], [1], [], [1, 2]]
    assert scheduler.next_run_at() == 8


def test_failing_one_shot_job_is_recorded_and_errors_accumulate():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)

    def first_error():
        raise KeyError("x")

    def second_error():
        raise RuntimeError("y")

    scheduler.once(1, first_error)
    scheduler.once(2, second_error)
    clock.now = 1
    assert scheduler.run_pending() == [1]
    clock.now = 2
    assert scheduler.run_pending() == [2]
    assert [job_id for job_id, _ in scheduler.errors] == [1, 2]
    assert isinstance(scheduler.errors[1][1], RuntimeError)
    assert scheduler.next_run_at() is None
    assert scheduler.cancel(2) is False


def test_job_ids_keep_increasing_after_cancel():
    scheduler = Scheduler(FakeClock(0))
    assert scheduler.every(1, lambda: None) == 1
    assert scheduler.cancel(1) is True
    assert scheduler.once(1, lambda: None) == 2
    assert scheduler.every(1, lambda: None) == 3


def test_job_cancelling_a_later_selected_job_and_non_finite_times():
    clock = [0.0]
    s = Scheduler(lambda: clock[0])
    ran = []
    second = []
    first = s.every(1, lambda: ran.append(s.cancel(second[0])))
    second.append(s.once(1, lambda: ran.append("second")))
    clock[0] = 5.0
    assert s.run_pending() == [first]
    assert ran == [True]
    assert s.next_run_at() == 2.0
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            s.every(bad, lambda: None)
        with pytest.raises(ValueError):
            s.once(bad, lambda: None)


def test_later_selected_jobs_still_run_after_one_was_cancelled_mid_run():
    clock = [0.0]
    s = Scheduler(lambda: clock[0])
    ran = []
    ids = []
    ids.append(s.every(1, lambda: s.cancel(ids[1])))
    ids.append(s.once(2, lambda: ran.append("cancelled")))
    ids.append(s.once(3, lambda: ran.append("third")))
    clock[0] = 5.0
    assert s.run_pending() == [ids[0], ids[2]]
    assert ran == ["third"]
