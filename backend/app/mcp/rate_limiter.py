import asyncio
import time


class AsyncRateLimiter:
    """Simple async rate limiter for all AMap MCP calls."""

    def __init__(self, min_interval_seconds: float = 0.8):
        self.min_interval_seconds = min_interval_seconds
        self._lock = asyncio.Lock()
        self._last_call_at = 0.0

    async def wait_for_turn(self) -> None:
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_call_at
            remaining = self.min_interval_seconds - elapsed
            if remaining > 0:
                await asyncio.sleep(remaining)
            self._last_call_at = time.monotonic()


amap_rate_limiter = AsyncRateLimiter(min_interval_seconds=0.8)
