"""Bounded waits; running network calls cannot be forcibly cancelled."""
import time
from concurrent.futures import ThreadPoolExecutor


def bounded_call(deadline, fn, /, *args, **kwargs):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError('Investigation time budget exhausted')
    pool = ThreadPoolExecutor(max_workers=1)
    future = pool.submit(fn, *args, **kwargs)
    try:
        return future.result(timeout=remaining)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
