import time
from collections import defaultdict, deque
from typing import Deque, Dict, Tuple

from fastapi import HTTPException, status


class InMemoryRateLimiter:
	def __init__(self, max_requests: int, window_seconds: int):
		self.max_requests = max_requests
		self.window_seconds = window_seconds
		self._hits: Dict[str, Deque[float]] = defaultdict(deque)

	def check(self, key: str):
		now = time.time()
		window_start = now - self.window_seconds
		q = self._hits[key]
		# evict old timestamps
		while q and q[0] < window_start:
			q.popleft()
		if len(q) >= self.max_requests:
			raise HTTPException(
				status_code=status.HTTP_429_TOO_MANY_REQUESTS,
				detail="Rate limit exceeded. Please try again later.",
			)
		q.append(now)


