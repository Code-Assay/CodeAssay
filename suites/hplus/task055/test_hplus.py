from datetime import datetime, timedelta, timezone

from src.solution import append_log


def test_rule01_each_call_adds_to_the_end_of_the_file(tmp_path):
    """Rule 1: appends a single line to the [...] text file at `path`"""
    p = tmp_path / "events.log"
    p.write_text("kept before\n", encoding="utf-8")
    append_log(str(p), "first", timestamp=False)
    append_log(str(p), "second", timestamp=False)
    append_log(str(p), "third", timestamp=False)
    assert p.read_text(encoding="utf-8").splitlines() == ["kept before", "first", "second", "third"]


def test_rule02_file_is_written_as_utf8(tmp_path):
    """Rule 2: the UTF-8 text file"""
    accents = "café déjà vu"
    kanji = "日本語"
    p = tmp_path / "unicode.log"
    append_log(str(p), accents, timestamp=False)
    append_log(str(p), kanji, timestamp=False)
    text = p.read_bytes().decode("utf-8")
    assert accents in text
    assert kanji in text


def test_rule07_timestamp_is_the_current_time(tmp_path):
    """Rule 7: <ts> is the current time"""
    p = tmp_path / "clock.log"
    before = datetime.now(timezone.utc)
    append_log(str(p), "tick")
    after = datetime.now(timezone.utc)
    ts = datetime.fromisoformat(p.read_text(encoding="utf-8").split(" ", 1)[0])
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    # One second of slack on each side: the timestamp has seconds precision.
    slack = timedelta(seconds=1)
    assert before - slack <= ts <= after + slack


def test_rule11_line_without_timestamp_is_just_the_message(tmp_path):
    r'''Rule 11: When timestamp is False the line is just "<message>\n"'''
    p = tmp_path / "plain.log"
    append_log(str(p), "disk at 91 percent", timestamp=False)
    assert p.read_text(encoding="utf-8") == "disk at 91 percent\n"
    q = tmp_path / "other.log"
    append_log(str(q), "2 retries", timestamp=False)
    assert q.read_text(encoding="utf-8") == "2 retries\n"


def test_rule12_returns_none(tmp_path):
    """Rule 12: The function returns None"""
    p = tmp_path / "ret.log"
    assert append_log(str(p), "with stamp") is None
    assert append_log(str(p), "without stamp", timestamp=False) is None


def test_rule13_worked_example(tmp_path, monkeypatch):
    '''Rule 13: Example: append_log("run.log", "started")'''
    monkeypatch.chdir(tmp_path)
    append_log("run.log", "started")
    text = (tmp_path / "run.log").read_text(encoding="utf-8")
    assert text.endswith(" started\n")
