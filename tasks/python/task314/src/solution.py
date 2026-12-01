class Logger:
    """Base logger; every method is abstract."""

    def info(self, msg: str) -> None:
        raise NotImplementedError

    def warn(self, msg: str) -> None:
        raise NotImplementedError

    def error(self, msg: str) -> None:
        raise NotImplementedError

    @property
    def entries(self) -> list[tuple[str, str]]:
        raise NotImplementedError


def _check(msg: str) -> None:
    if not isinstance(msg, str):
        raise TypeError("msg must be str")


class ListLogger(Logger):
    def __init__(self) -> None:
        self._entries: list[tuple[str, str]] = []

    def _log(self, level: str, msg: str) -> None:
        _check(msg)
        self._entries.append((level, msg))

    def info(self, msg: str) -> None:
        self._log("info", msg)

    def warn(self, msg: str) -> None:
        self._log("warn", msg)

    def error(self, msg: str) -> None:
        self._log("error", msg)

    @property
    def entries(self) -> list[tuple[str, str]]:
        return list(self._entries)


class NullLogger(Logger):
    def info(self, msg: str) -> None:
        _check(msg)

    def warn(self, msg: str) -> None:
        _check(msg)

    def error(self, msg: str) -> None:
        _check(msg)

    @property
    def entries(self) -> list[tuple[str, str]]:
        return []


def make_logger(enabled: bool) -> Logger:
    return ListLogger() if enabled else NullLogger()


class Service:
    def __init__(self, logger: Logger) -> None:
        if not isinstance(logger, Logger):
            raise TypeError("logger must be a Logger")
        self.logger = logger

    def run(self, x: int) -> int:
        self.logger.info("run " + str(x))
        return x * 2
