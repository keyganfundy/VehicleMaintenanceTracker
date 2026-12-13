"""Reusable decorators used by the application."""

from __future__ import annotations

import functools
import logging
import time
from collections.abc import Callable
from typing import Any, TypeVar


F = TypeVar("F", bound=Callable[..., Any])
logger = logging.getLogger("vehicle_tracker")


def timed(function: F) -> F:
    """Log how long a data or analysis function takes to execute."""

    @functools.wraps(function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        started = time.perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - started) * 1000
            logger.info("%s completed in %.2f ms", function.__qualname__, elapsed_ms)

    return wrapper  # type: ignore[return-value]

