"""A simulated monotonic clock, so every run and every test is repeatable."""


class SimClock:
    def __init__(self, start_ms: int = 0):
        self._now_ms = start_ms

    def now_ms(self) -> int:
        return self._now_ms

    def advance(self, ms: int) -> int:
        if ms < 0:
            raise ValueError("a monotonic clock cannot go backwards")
        self._now_ms += ms
        return self._now_ms
