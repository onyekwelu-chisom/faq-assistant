import time
from collections import defaultdict, deque
from threading import Lock


class RateLimiter:
    """Allow at most max_requests per window_seconds for each key."""

    def __init__(self, max_requests, window_seconds, clock=time.monotonic):
        self.max_requests = max_requests
        self.window = window_seconds
        self.clock = clock
        self.hits = defaultdict(deque)
        self.lock = Lock()

    def check(self, key):
        """Return 0 if the request is allowed, otherwise the seconds to wait."""
        now = self.clock()
        with self.lock:
            hits = self.hits[key]
            while hits and now - hits[0] >= self.window:
                hits.popleft()
            if len(hits) >= self.max_requests:
                return int(self.window - (now - hits[0])) + 1
            hits.append(now)
            return 0