"""Exponential backoff per le chiamate a Vertex AI.

Quando la quota è esaurita Vertex AI risponde 429 (resource exhausted): invece di ripetere
subito la stessa richiesta si riprova dopo una pausa che raddoppia a ogni tentativo.
"""

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable
from typing import TypeVar

from google.genai import errors

log = logging.getLogger(__name__)

T = TypeVar("T")

_MAX_ATTEMPTS = 5
_FIRST_DELAY_SECONDS = 1.0
_RETRYABLE_CODES = (429, 503)


def _is_retryable(exc: errors.APIError) -> bool:
    return exc.code in _RETRYABLE_CODES


def call_with_backoff[T](fn: Callable[[], T]) -> T:
    delay = _FIRST_DELAY_SECONDS
    for attempt in range(1, _MAX_ATTEMPTS + 1):
        try:
            return fn()
        except errors.APIError as exc:
            if not _is_retryable(exc) or attempt == _MAX_ATTEMPTS:
                raise
            log.warning("Vertex AI %s, nuovo tentativo tra %.0fs", exc.code, delay)
            time.sleep(delay)
            delay *= 2
    raise AssertionError("unreachable")


async def acall_with_backoff[T](fn: Callable[[], Awaitable[T]]) -> T:
    delay = _FIRST_DELAY_SECONDS
    for attempt in range(1, _MAX_ATTEMPTS + 1):
        try:
            return await fn()
        except errors.APIError as exc:
            if not _is_retryable(exc) or attempt == _MAX_ATTEMPTS:
                raise
            log.warning("Vertex AI %s, nuovo tentativo tra %.0fs", exc.code, delay)
            await asyncio.sleep(delay)
            delay *= 2
    raise AssertionError("unreachable")
