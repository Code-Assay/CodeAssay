import pytest

from src.solution import Scheduler


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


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


def test_non_callable_fn_raises_type_error():
    scheduler = Scheduler(FakeClock(0))
    with pytest.raises(TypeError):
        scheduler.every(1, 5)
    with pytest.raises(TypeError):
        scheduler.once(1, "fn")
    assert scheduler.next_run_at() is None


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


def test_periodic_job_is_not_due_before_first_interval():
    clock = FakeClock(0)
    scheduler = Scheduler(clock)
    scheduler.every(10, lambda: None)
    clock.now = 9
    assert scheduler.run_pending() == []
    clock.now = 10
    assert scheduler.run_pending() == [1]
    assert scheduler.next_run_at() == 20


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


def test_job_ids_keep_increasing_after_cancel():
    scheduler = Scheduler(FakeClock(0))
    assert scheduler.every(1, lambda: None) == 1
    assert scheduler.cancel(1) is True
    assert scheduler.once(1, lambda: None) == 2
    assert scheduler.every(1, lambda: None) == 3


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
