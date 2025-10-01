"""
Cyber Trackr Helper - High-level convenience methods for cyber.trackr.live API.

This module provides idiomatic Python helpers on top of the generated client.

Features:
- Smart search with fuzzy matching (handles "Red Hat", "RedHat", "red_hat")
- Severity filtering and grouping
- ID parsing utilities (V-IDs, SV-IDs, SRG-IDs, CCI-IDs, RMF controls)
- Cross-reference mapping (STIG → CCI → RMF)
- RMF control family information
- Optional HTTP caching with hishel (RFC 9111 compliant)
- Optional rate limiting to respect API limits

Installation:
    Basic (no caching/rate limiting):
        pip install cyber-trackr-live

    With optimizations (recommended):
        pip install cyber-trackr-live[optimizations]
        # OR manually:
        pip install cyber-trackr-live hishel ratelimit

Usage:
    >>> from cyber_trackr_helper import CyberTrackrHelper
    >>>
    >>> # Production setup with caching and rate limiting
    >>> helper = CyberTrackrHelper(
    ...     enable_cache=True,
    ...     cache_ttl=3600,
    ...     rate_limit_per_second=10
    ... )
"""

from .client import CyberTrackrHelper
from .utilities import (
    normalize_search_term,
    fuzzy_match_score,
    parse_v_id,
    parse_sv_id,
    parse_srg_id,
    parse_cci_id,
    parse_rmf_control,
    get_control_family_name,
    filter_by_severity,
    group_by_severity,
)

# Cache and rate limiting are optional imports
try:
    from .cache import CacheConfig, create_cached_client
    from .rate_limit import RateLimiter, batch_rate_limited, single_rate_limited

    _OPTIMIZATIONS_AVAILABLE = True
except ImportError:
    _OPTIMIZATIONS_AVAILABLE = False

__all__ = [
    "CyberTrackrHelper",
    # Utility functions
    "normalize_search_term",
    "fuzzy_match_score",
    "parse_v_id",
    "parse_sv_id",
    "parse_srg_id",
    "parse_cci_id",
    "parse_rmf_control",
    "get_control_family_name",
    "filter_by_severity",
    "group_by_severity",
]

# Add cache/rate limit exports if available
if _OPTIMIZATIONS_AVAILABLE:
    __all__.extend(
        [
            "CacheConfig",
            "create_cached_client",
            "RateLimiter",
            "batch_rate_limited",
            "single_rate_limited",
        ]
    )
