import time
from collections import defaultdict, deque
from fastapi import HTTPException, status
from ..config import settings

_buckets: dict[str, deque[float]] = defaultdict(deque)

def rate_limit(key: str) -> None:
    now = time.time()
    window = settings.RATE_LIMIT_WINDOW_SEC
    limit = settings.RATE_LIMIT_REQUESTS

    q = _buckets[key]
    while q and (now - q[0]) > window:
        q.popleft()

    if len(q) >= limit:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")

    q.append(now)
