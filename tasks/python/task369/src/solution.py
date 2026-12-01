import math


class LoginThrottle:
    def __init__(self, base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 300.0,
                 ip_limit: int = 20, ip_window: float = 3600.0) -> None:
        for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "ip_window")):
            if (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) or value <= 0):
                raise ValueError(f"{name} must be a finite positive number")
        if isinstance(ip_limit, bool) or not isinstance(ip_limit, int) or ip_limit < 1:
            raise ValueError("ip_limit must be a positive int")
        self._base, self._factor, self._max = float(base_delay), float(factor), float(max_delay)
        self._ip_limit, self._ip_window = ip_limit, float(ip_window)
        self._pairs: dict = {}   # (user, ip) -> list of failure times
        self._ips: dict = {}     # ip -> list of failure times

    @staticmethod
    def _check(user, ip) -> None:
        if not isinstance(user, str) or not user or not isinstance(ip, str) or not ip:
            raise ValueError("user and ip must be non-empty str")

    def _delay(self, failures: int) -> float:
        if failures < 2:
            return 0.0
        try:
            grown = self._base * self._factor ** (failures - 2)
        except OverflowError:
            grown = math.inf
        return min(self._max, grown)

    def record_failure(self, user: str, ip: str, now: float) -> float:
        self._check(user, ip)
        times = self._pairs.setdefault((user, ip), [])
        times.append(now)
        self._ips.setdefault(ip, []).append(now)
        return self._delay(len(times))

    def delay_for(self, user: str, ip: str) -> float:
        self._check(user, ip)
        return self._delay(len(self._pairs.get((user, ip), [])))

    def allowed(self, user: str, ip: str, now: float) -> bool:
        self._check(user, ip)
        recent = [t for t in self._ips.get(ip, []) if t > now - self._ip_window]
        if len(recent) >= self._ip_limit:
            return False
        times = self._pairs.get((user, ip), [])
        if times and now < times[-1] + self._delay(len(times)):
            return False
        return True

    def record_success(self, user: str, ip: str) -> None:
        self._check(user, ip)
        self._pairs.pop((user, ip), None)
