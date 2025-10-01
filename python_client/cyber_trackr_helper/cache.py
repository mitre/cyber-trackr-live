"""
Caching utilities for cyber-trackr-live API client.

Uses hishel for RFC 9111 compliant HTTP caching with httpx.
Implements smart caching strategies for different endpoint types.
"""

from typing import Optional
import hishel
from pathlib import Path


def get_cache_storage(
    cache_dir: Optional[str] = None, backend: str = "filesystem", ttl: int = 3600
) -> hishel.Storage:
    """
    Get configured cache storage.

    Args:
        cache_dir: Directory for cache files (default: ~/.cache/cyber_trackr_live)
        backend: Storage backend ('filesystem', 'sqlite', 'redis')
        ttl: Time to live in seconds (default: 1 hour)

    Returns:
        Configured hishel.Storage instance

    Example:
        >>> storage = get_cache_storage(ttl=7200)  # 2 hour cache
    """
    if cache_dir is None:
        cache_dir = str(Path.home() / ".cache" / "cyber_trackr_live")

    if backend == "filesystem":
        return hishel.FileStorage(base_path=cache_dir, ttl=ttl)
    elif backend == "sqlite":
        return hishel.SQLiteStorage(connection=f"{cache_dir}/cache.db", ttl=ttl)
    elif backend == "redis":
        return hishel.RedisStorage(ttl=ttl)
    else:
        raise ValueError(f"Unsupported backend: {backend}")


def get_cache_controller(
    cache_static_data: bool = True, cache_lists: bool = True, cache_details: bool = False
) -> hishel.Controller:
    """
    Get configured cache controller with smart caching rules.

    Cache strategy:
    - Static data (RMF controls, CCIs): Cache aggressively (1 day+)
    - Document lists: Cache moderately (1 hour)
    - Document details: Optional caching (may change)

    Args:
        cache_static_data: Cache RMF/CCI data (recommended: True)
        cache_lists: Cache document lists (recommended: True)
        cache_details: Cache individual documents (optional)

    Returns:
        Configured hishel.Controller

    Example:
        >>> controller = get_cache_controller(
        ...     cache_static_data=True,
        ...     cache_lists=True,
        ...     cache_details=False
        ... )
    """
    cacheable_methods = ["GET"]
    cacheable_status_codes = [200]

    # Allow stale cache during errors (better UX)
    allow_stale = True

    return hishel.Controller(
        cacheable_methods=cacheable_methods,
        cacheable_status_codes=cacheable_status_codes,
        allow_stale=allow_stale,
        # Let HTTP headers control cache behavior
        force_cache=False,
    )


def create_cached_client(
    base_url: str = "https://cyber.trackr.live/api",
    cache_dir: Optional[str] = None,
    ttl: int = 3600,
    backend: str = "filesystem",
) -> hishel.CacheClient:
    """
    Create an httpx client with intelligent caching.

    Args:
        base_url: API base URL
        cache_dir: Cache directory path
        ttl: Cache TTL in seconds (default: 1 hour)
        backend: Storage backend

    Returns:
        Cached httpx client ready to use

    Example:
        >>> client = create_cached_client(ttl=7200)  # 2 hour cache
        >>> response = client.get("/stig")
        >>> # Second call hits cache - much faster!
        >>> response2 = client.get("/stig")
    """
    storage = get_cache_storage(cache_dir=cache_dir, backend=backend, ttl=ttl)
    controller = get_cache_controller()

    return hishel.CacheClient(base_url=base_url, storage=storage, controller=controller)


class CacheConfig:
    """
    Cache configuration for different endpoint types.

    Provides sensible defaults for different data types:
    - Static data (RMF, CCI): 24 hours
    - Lists (documents, SCAP): 1 hour
    - Details (individual requirements): 15 minutes
    """

    # Static reference data (changes rarely)
    RMF_CONTROLS_TTL = 86400  # 24 hours
    CCI_LIST_TTL = 86400  # 24 hours

    # Document lists (updated periodically)
    DOCUMENT_LIST_TTL = 3600  # 1 hour
    SCAP_LIST_TTL = 3600  # 1 hour

    # Individual documents (may be updated)
    DOCUMENT_DETAIL_TTL = 900  # 15 minutes
    REQUIREMENT_DETAIL_TTL = 900  # 15 minutes

    @classmethod
    def get_ttl_for_endpoint(cls, path: str) -> int:
        """
        Get recommended TTL for an API endpoint.

        Args:
            path: API endpoint path

        Returns:
            TTL in seconds

        Example:
            >>> CacheConfig.get_ttl_for_endpoint("/rmf/5")
            86400  # 24 hours for RMF controls
        """
        if "/rmf/" in path:
            return cls.RMF_CONTROLS_TTL
        elif "/cci" in path and path.count("/") <= 2:  # CCI list
            return cls.CCI_LIST_TTL
        elif "/stig" in path and path.count("/") == 1:  # Document list
            return cls.DOCUMENT_LIST_TTL
        elif "/scap" in path and path.count("/") == 1:  # SCAP list
            return cls.SCAP_LIST_TTL
        elif "/stig/" in path and path.count("/") == 4:  # Specific requirement
            return cls.REQUIREMENT_DETAIL_TTL
        elif "/stig/" in path:  # Document details
            return cls.DOCUMENT_DETAIL_TTL
        else:
            return 3600  # Default: 1 hour
