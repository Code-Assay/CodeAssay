import os
import stat

from src.solution import atomic_write


def test_rule02_content_is_stored_as_utf8(tmp_path):
    """Rule 2: (UTF-8)"""
    first = tmp_path / "greeting.txt"
    text = "Grüße, señor"
    atomic_write(str(first), text)
    assert first.read_bytes() == text.encode("utf-8")
    second = tmp_path / "signs.txt"
    text = "日本語 ✓"
    atomic_write(str(second), text)
    assert second.read_bytes() == text.encode("utf-8")


def test_rule03_failed_write_leaves_the_old_file_complete(tmp_path):
    """Rule 3: atomically: write to a temporary file in the same directory, then os.replace it onto `path` so a reader never sees a partial file"""
    p = tmp_path / "ledger.txt"
    old = b"balance=100\nowner=ann\n"
    p.write_bytes(old)
    # a lone surrogate cannot be encoded as UTF-8, so this write cannot be completed
    try:
        atomic_write(str(p), "balance=250\nowner=\ud800\n")
    except Exception:
        # the new content never reached `path`, so a reader must still find the whole old file
        assert p.read_bytes() == old


def test_rule05_existing_file_keeps_its_mode(tmp_path):
    """Rule 5: When `path` already exists, the new file must keep the same permission mode as the file it replaces (do not tighten it to the temp file's private 0600)"""
    for name, mode in (("group.txt", 0o640), ("tool.sh", 0o755)):
        p = tmp_path / name
        p.write_text("before")
        os.chmod(str(p), mode)
        atomic_write(str(p), "after")
        assert stat.S_IMODE(os.stat(str(p)).st_mode) == mode


def test_rule06_new_file_gets_default_mode_under_the_umask(tmp_path):
    """Rule 6: For a new file use the normal default mode (0666 masked by the process umask)"""
    saved = os.umask(0o022)
    try:
        first = tmp_path / "first.txt"
        atomic_write(str(first), "a")
        assert stat.S_IMODE(os.stat(str(first)).st_mode) == 0o644
        os.umask(0o027)
        second = tmp_path / "second.txt"
        atomic_write(str(second), "b")
        assert stat.S_IMODE(os.stat(str(second)).st_mode) == 0o640
    finally:
        os.umask(saved)


def test_rule09_no_temporary_file_after_a_failed_write(tmp_path):
    """Rule 9: On any error no temporary file is left behind"""
    # the target is an existing directory, so the file cannot be put in its place
    target = tmp_path / "taken"
    target.mkdir()
    try:
        atomic_write(str(target), "data")
    except Exception:
        pass
    assert [x.name for x in tmp_path.iterdir()] == ["taken"]
    assert list(target.iterdir()) == []
