"""App-side OTP limits, shared by all sessions in one server process.

These sit in front of the provider's own limits (Supabase: Authentication -> Rate Limits), which are the real
protection because they also apply to anyone calling the API directly."""
import threading
import time
from collections import defaultdict, deque

from .errors import AuthError


class OtpLimiter:
    def __init__(self, resend_seconds=60, max_sends_per_hour=5, max_verify_attempts=5, clock=time.time):
        self.resend_seconds, self.max_sends, self.max_attempts = resend_seconds, max_sends_per_hour, max_verify_attempts
        self.clock = clock
        self._sends = defaultdict(deque)
        self._attempts = defaultdict(int)
        self._lock = threading.Lock()

    def _prune(self, phone, now):
        q = self._sends[phone]
        while q and now - q[0] >= 3600:
            q.popleft()
        return q

    def check_send(self, phone):
        with self._lock:
            now = self.clock()
            q = self._prune(phone, now)
            if q and now - q[-1] < self.resend_seconds:
                raise AuthError("cooldown", wait_seconds=int(self.resend_seconds - (now - q[-1])) + 1)
            if len(q) >= self.max_sends:
                raise AuthError("hourly_limit", wait_seconds=int(3600 - (now - q[0])) + 1)

    def record_send(self, phone):
        with self._lock:
            self._sends[phone].append(self.clock())
            self._attempts[phone] = 0

    def seconds_until_resend(self, phone) -> int:
        with self._lock:
            q = self._prune(phone, self.clock())
            return max(0, int(self.resend_seconds - (self.clock() - q[-1])) + 1) if q else 0

    def check_verify(self, phone):
        with self._lock:
            if self._attempts[phone] >= self.max_attempts:
                raise AuthError("too_many_attempts")

    def record_failed_verify(self, phone):
        with self._lock:
            self._attempts[phone] += 1

    def reset(self, phone):
        with self._lock:
            self._attempts.pop(phone, None)
