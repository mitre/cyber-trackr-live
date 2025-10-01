"""
Rate limiting utilities for cyber-trackr-live API client.

Implements respectful rate limiting to avoid overwhelming the API.
Uses the ratelimit library with sensible defaults.
"""

from ratelimit import limits, sleep_and_retry
from typing import Callable
import functools


# Default rate limits (conservative approach)
DEFAULT_CALLS_PER_SECOND = 10  # Max 10 requests per second
DEFAULT_CALLS_PER_MINUTE = 100  # Max 100 requests per minute


def rate_limited(calls: int = DEFAULT_CALLS_PER_SECOND, period: int = 1) -> Callable:
    """
    Decorator to rate limit API calls with automatic retry.

    Combines sleep_and_retry with limits decorator for automatic
    handling of rate limits.

    Args:
        calls: Number of calls allowed
        period: Time period in seconds

    Returns:
        Decorated function

    Example:
        >>> @rate_limited(calls=5, period=1)
        ... def fetch_data():
        ...     return client.get("/stig")
    """

    def decorator(func):
        @sleep_and_retry
        @limits(calls=calls, period=period)
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        return wrapper

    return decorator


class RateLimiter:
    """
    Configurable rate limiter for API operations.

    Provides different rate limits for different operation types:
    - Batch operations: More conservative (slower)
    - Single requests: Normal rate
    - Read-only operations: Can be faster
    """

    # Conservative limits for batch operations
    BATCH_CALLS_PER_SECOND = 5
    BATCH_CALLS_PER_MINUTE = 50

    # Normal limits for single requests
    SINGLE_CALLS_PER_SECOND = 10
    SINGLE_CALLS_PER_MINUTE = 100

    # Faster limits for cached/read-heavy operations
    READ_CALLS_PER_SECOND = 20
    READ_CALLS_PER_MINUTE = 200

    @classmethod
    def for_batch_operation(cls) -> Callable:
        """
        Rate limiter for batch operations (fetching many items).

        Returns:
            Decorator configured for batch operations

        Example:
            >>> @RateLimiter.for_batch_operation()
            ... def fetch_all_requirements(self, stig):
            ...     # Batch fetch logic
        """
        return rate_limited(calls=cls.BATCH_CALLS_PER_SECOND, period=1)

    @classmethod
    def for_single_request(cls) -> Callable:
        """
        Rate limiter for single API requests.

        Returns:
            Decorator configured for single requests
        """
        return rate_limited(calls=cls.SINGLE_CALLS_PER_SECOND, period=1)

    @classmethod
    def for_read_operation(cls) -> Callable:
        """
        Rate limiter for read-heavy operations (likely cached).

        Returns:
            Decorator configured for read operations
        """
        return rate_limited(calls=cls.READ_CALLS_PER_SECOND, period=1)

    @classmethod
    def custom(cls, calls_per_second: int) -> Callable:
        """
        Create custom rate limiter.

        Args:
            calls_per_second: Number of calls per second

        Returns:
            Custom rate limiter decorator
        """
        return rate_limited(calls=calls_per_second, period=1)


# Pre-configured decorators for convenience
batch_rate_limited = RateLimiter.for_batch_operation()
single_rate_limited = RateLimiter.for_single_request()
read_rate_limited = RateLimiter.for_read_operation()
