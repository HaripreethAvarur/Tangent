"""Counts recent attempts per key (for example "login:<address>:<email>") and refuses too many.
A sliding window: only attempts in the last few minutes count."""

import threading  # requests run on several threads, so the counts need a lock
import time  # a clock that never jumps backwards
from collections import defaultdict, deque  # a list of attempt times per key

from fastapi import HTTPException  # the 429 answer

from app import settings  # read as settings.RATE_LIMITS_ENABLED so tests can switch it at runtime

attempt_times_by_key: dict[str, deque[float]] = defaultdict(deque)  # key to times of recent attempts
counts_lock = threading.Lock()


def allow_attempt(key: str, limit: int, window_seconds: int) -> bool:
    """Record one attempt and say whether it is within the limit."""
    if not settings.RATE_LIMITS_ENABLED:
        return True
    now = time.monotonic()
    with counts_lock:
        recent = attempt_times_by_key[key]
        while recent and recent[0] <= now - window_seconds:  # forget attempts older than the window
            recent.popleft()
        if len(recent) >= limit:
            return False
        recent.append(now)
        return True


def require_allowance(key: str, limit: int, window_seconds: int) -> None:
    """Answer 429 Too Many Requests when the limit is reached."""
    if not allow_attempt(key, limit, window_seconds):
        raise HTTPException(status_code=429, detail="Too many attempts. Please wait a few minutes and try again.")


def forget_quiet_keys() -> int:
    """Drop keys with no recent attempts, so memory does not grow forever. Run by the background tidy-up."""
    oldest_kept = time.monotonic() - settings.RATE_LIMIT_WINDOW_SECONDS
    with counts_lock:
        quiet_keys = [key for key, times in attempt_times_by_key.items() if not times or times[-1] <= oldest_kept]
        for key in quiet_keys:
            del attempt_times_by_key[key]
    return len(quiet_keys)
