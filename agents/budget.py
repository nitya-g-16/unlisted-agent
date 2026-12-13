"""Bounded waits; running network calls cannot be forcibly cancelled."""
import time
from contextvars import ContextVar, copy_context

active_deadline = ContextVar("active_deadline", default=float("inf"))
from concurrent.futures import ThreadPoolExecutor


def bounded_call(deadline, fn, /, *args, **kwargs):
    deadline = min(deadline, active_deadline.get())
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError('Investigation time budget exhausted')
    pool = ThreadPoolExecutor(max_workers=1)
    def invoke():
        token = active_deadline.set(deadline)
        try:
            return fn(*args, **kwargs)
        finally:
            active_deadline.reset(token)
    future = pool.submit(copy_context().run, invoke)
    try:
        return future.result(timeout=remaining)
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
