import time


class GroqRateLimiter:
    """Prosty rate limiter oparty na minimalnym odstępie między zapytaniami."""

    def __init__(self, rpm_limit: int):
        self.min_interval = 60.0 / max(rpm_limit, 1)
        self.last_request_time = 0.0

    def wait_if_needed(self):
        """Czeka, jeśli od ostatniego zapytania minęło zbyt mało czasu."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request_time = time.time()
