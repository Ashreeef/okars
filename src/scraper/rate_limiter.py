import time


class RateLimiter:
    """Token bucket — enforces a minimum interval between calls."""

    def __init__(self, requests_per_second: float = 0.4):  # default: 1 req / 2.5s
        self._min_interval = 1.0 / requests_per_second
        self._last_call = 0.0

    def wait(self):
        elapsed = time.monotonic() - self._last_call
        remaining = self._min_interval - elapsed
        if remaining > 0:
            time.sleep(remaining)
        self._last_call = time.monotonic()
