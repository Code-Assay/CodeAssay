import contextlib
import os
import tempfile
from typing import IO, Callable


class ValidationError(ValueError):
    pass


def replace_file(
    path: str,
    writer: Callable[[IO[str]], None],
    backups: int = 1,
    validate: Callable[[str], bool] | None = None,
) -> str | None:
    if backups < 0:
        raise ValueError("backups must not be negative")
    directory = os.path.dirname(os.path.abspath(path))
    fd, temp = tempfile.mkstemp(prefix="." + os.path.basename(path) + ".", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            writer(fh)
            fh.flush()
            os.fsync(fh.fileno())
        if validate is not None:
            with open(temp, "r", encoding="utf-8") as fh:
                content = fh.read()
            if not validate(content):
                raise ValidationError(f"validation failed for {path}")
    except BaseException:
        try:
            os.remove(temp)
        except FileNotFoundError:
            pass
        raise
    newest = None
    try:
        if backups > 0 and os.path.exists(path):
            for i in range(backups - 1, 0, -1):
                older = f"{path}.bak{i}"
                if os.path.exists(older):
                    os.replace(older, f"{path}.bak{i + 1}")
            newest = f"{path}.bak1"
            # link rather than move, so path itself never disappears
            with contextlib.suppress(FileNotFoundError):
                os.remove(newest)
            os.link(path, newest)
        os.replace(temp, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.remove(temp)
        raise
    return newest
