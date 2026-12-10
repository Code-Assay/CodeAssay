import os
import threading

import pytest

from src.solution import FileLock


def test_rule08_file_without_final_newline_is_stale(tmp_path):
    """Rule 8: a missing final newline [...] all count as stale"""
    p = str(tmp_path / "job.lock")
    with open(p, "w") as fh:
        fh.write("4321\n250.0")
    lock = FileLock(p, 60.0, clock=lambda: 250.0, pid_alive=lambda pid: True)
    assert lock.acquire() is True


def test_rule09_file_with_a_third_line_is_stale(tmp_path):
    """Rule 9: a third line [...] all count as stale"""
    for i, extra in enumerate(("owner: build-7\n", "4321\n", "x")):
        p = str(tmp_path / f"job{i}.lock")
        with open(p, "w") as fh:
            fh.write("4321\n250.0\n" + extra)
        lock = FileLock(p, 60.0, clock=lambda: 250.0, pid_alive=lambda pid: True)
        assert lock.acquire() is True


def test_rule10_file_with_unparsable_fields_is_stale(tmp_path):
    """Rule 10: or unparsable fields all count as stale"""
    for i, content in enumerate(("abc\n250.0\n", "4321\nyesterday\n", "4321\n\n")):
        p = str(tmp_path / f"job{i}.lock")
        with open(p, "w") as fh:
            fh.write(content)
        lock = FileLock(p, 60.0, clock=lambda: 250.0, pid_alive=lambda pid: True)
        assert lock.acquire() is True


def test_rule12_age_of_exactly_stale_seconds_is_not_stale(tmp_path):
    """Rule 12: (exactly stale_seconds is not stale)"""
    p = str(tmp_path / "job.lock")
    holder = FileLock(p, 7.5, clock=lambda: 40.0, pid_alive=lambda pid: True)
    assert holder.acquire() is True
    contender = FileLock(p, 7.5, clock=lambda: 47.5, pid_alive=lambda pid: True)
    assert contender.acquire() is False
    q = str(tmp_path / "other.lock")
    with open(q, "w") as fh:
        fh.write("4321\n100.0\n")
    contender = FileLock(q, 64.0, clock=lambda: 164.0, pid_alive=lambda pid: True)
    assert contender.acquire() is False


def test_rule15_stale_file_that_vanished_before_the_removal_is_ignored(tmp_path):
    """Rule 15: (a file that vanished meanwhile is ignored)"""
    p = str(tmp_path / "job.lock")
    with open(p, "w") as fh:
        fh.write("4321\n250.0\n")

    def probe(pid):
        if os.path.exists(p):
            os.remove(p)
        return False

    lock = FileLock(p, 60.0, clock=lambda: 250.0, pid_alive=probe)
    assert lock.acquire() is True


def test_rule17_empty_file_is_stale(tmp_path):
    """Rule 17: sees an empty file and treats it as stale"""
    p = str(tmp_path / "job.lock")
    with open(p, "w"):
        pass
    lock = FileLock(p, 60.0, clock=lambda: 250.0, pid_alive=lambda pid: True)
    assert lock.acquire() is True


def test_rule19_next_attempt_comes_after_a_sleep_of_poll_seconds(tmp_path):
    """Rule 19: and otherwise sleeps poll seconds with time.sleep and loops"""
    p = str(tmp_path / "job.lock")
    holder = FileLock(p, 3600.0)
    assert holder.acquire() is True
    checked = threading.Event()

    def probe(pid):
        checked.set()
        return True

    waiter = FileLock(p, 3600.0, pid_alive=probe)
    thread = threading.Thread(target=lambda: waiter.acquire(timeout=60.0, poll=4.0), daemon=True)
    thread.start()
    # The waiter found a file that is not stale, so it now sleeps for 4 seconds.
    checked.wait(30.0)
    holder.release()
    thread.join(0.25)
    assert thread.is_alive()
    thread.join(30.0)


def test_rule23_release_returns_none(tmp_path):
    """Rule 23: release() -> None"""
    lock = FileLock(str(tmp_path / "job.lock"), 60.0)
    assert lock.acquire() is True
    assert lock.release() is None


def test_rule26_release_leaves_the_file_of_a_later_holder(tmp_path):
    """Rule 26: only when it still holds exactly the two lines this instance wrote [...] a file rewritten by a later holder after a stale takeover, is left alone"""
    p = str(tmp_path / "job.lock")
    first = FileLock(p, 20.0, clock=lambda: 5.0, pid_alive=lambda pid: True)
    assert first.acquire() is True
    second = FileLock(p, 20.0, clock=lambda: 80.0, pid_alive=lambda pid: True)
    assert second.acquire() is True
    with open(p) as fh:
        taken_over = fh.read()
    first.release()
    assert os.path.exists(p)
    with open(p) as fh:
        assert fh.read() == taken_over


def test_rule27_release_with_a_missing_file_leaves_it_missing(tmp_path):
    """Rule 27: a missing file [...] is left alone"""
    p = str(tmp_path / "job.lock")
    lock = FileLock(p, 60.0)
    assert lock.acquire() is True
    os.remove(p)
    lock.release()
    assert not os.path.exists(p)


def test_rule31_with_block_holds_the_lock(tmp_path):
    """Rule 31: __enter__ calls acquire() with the default arguments"""
    p = str(tmp_path / "job.lock")
    with FileLock(p, 45.0):
        assert os.path.exists(p)
        assert FileLock(p, 45.0).acquire() is False


def test_rule32_with_block_on_a_held_lock_raises_timeout_error(tmp_path):
    """Rule 32: raises TimeoutError when it returns False"""
    p = str(tmp_path / "job.lock")
    with open(p, "w") as fh:
        fh.write("4321\n250.0\n")
    with pytest.raises(TimeoutError):
        with FileLock(p, 60.0, clock=lambda: 250.0, pid_alive=lambda pid: True):
            pass
    q = str(tmp_path / "other.lock")
    holder = FileLock(q, 500.0)
    assert holder.acquire() is True
    with pytest.raises(TimeoutError):
        with FileLock(q, 500.0):
            pass


def test_rule33_enter_returns_the_instance(tmp_path):
    """Rule 33: and returns the instance"""
    lock = FileLock(str(tmp_path / "job.lock"), 45.0)
    with lock as entered:
        assert entered is lock


def test_rule34_leaving_the_with_block_releases_the_lock(tmp_path):
    """Rule 34: __exit__ calls release()"""
    p = str(tmp_path / "job.lock")
    lock = FileLock(p, 45.0)
    with lock:
        pass
    assert not os.path.exists(p)
    assert lock.locked is False
