"""
Utility functions for cyber-trackr-live helpers.

Uses Python standard libraries for robust text processing and data handling.
"""

import re
from typing import List, Dict, Any, Optional
from difflib import SequenceMatcher
from functools import lru_cache


def normalize_search_term(term: str) -> str:
    """
    Normalize a search term for flexible matching.

    Removes spaces, underscores, hyphens and converts to lowercase.
    Uses re module for efficient pattern replacement.

    Args:
        term: Search term to normalize

    Returns:
        Normalized search term

    Example:
        >>> normalize_search_term("Red Hat")
        'redhat'
        >>> normalize_search_term("Red_Hat")
        'redhat'
    """
    # Use re.sub for efficient pattern replacement
    normalized = re.sub(r"[\s_-]+", "", term.lower())
    return normalized


def fuzzy_match_score(search: str, target: str) -> float:
    """
    Calculate fuzzy match score between two strings.

    Uses difflib.SequenceMatcher for similarity scoring.

    Args:
        search: Search term
        target: Target string to match against

    Returns:
        Similarity score between 0.0 and 1.0

    Example:
        >>> fuzzy_match_score("RedHat", "Red_Hat")
        0.93  # High similarity
    """
    search_norm = normalize_search_term(search)
    target_norm = normalize_search_term(target)
    return SequenceMatcher(None, search_norm, target_norm).ratio()


def parse_v_id(v_id: str) -> Optional[int]:
    """
    Extract numeric portion from V-ID.

    Args:
        v_id: V-ID in format V-XXXXXX

    Returns:
        Numeric portion or None if invalid

    Example:
        >>> parse_v_id("V-214518")
        214518
    """
    match = re.match(r"^V-(\d{6})$", v_id)
    return int(match.group(1)) if match else None


def parse_sv_id(sv_id: str) -> Optional[Dict[str, Any]]:
    """
    Parse SV-ID into components.

    Args:
        sv_id: SV-ID in format SV-NNNNNNrRRRRRR_rule

    Returns:
        Dictionary with number, revision, and type

    Example:
        >>> parse_sv_id("SV-214518r997541_rule")
        {'number': 214518, 'revision': 997541, 'type': 'rule'}
    """
    match = re.match(r"^SV-(\d+)r(\d+)_(\w+)$", sv_id)
    if match:
        return {
            "number": int(match.group(1)),
            "revision": int(match.group(2)),
            "type": match.group(3),
        }
    return None


def parse_srg_id(srg_id: str) -> Optional[Dict[str, Any]]:
    """
    Parse SRG-ID into components.

    Args:
        srg_id: SRG-ID in format SRG-CAT-NNNNN-SUBCAT-NNNNN

    Returns:
        Dictionary with category, number, subcategory, subnumber

    Example:
        >>> parse_srg_id("SRG-NET-000015-ALG-000016")
        {
            'category': 'NET',
            'number': 15,
            'subcategory': 'ALG',
            'subnumber': 16
        }
    """
    match = re.match(r"^SRG-([A-Z]+)-(\d+)-([A-Z]+)-(\d+)$", srg_id)
    if match:
        return {
            "category": match.group(1),
            "number": int(match.group(2)),
            "subcategory": match.group(3),
            "subnumber": int(match.group(4)),
        }
    return None


def parse_cci_id(cci_id: str) -> Optional[int]:
    """
    Extract numeric portion from CCI-ID.

    Args:
        cci_id: CCI-ID in format CCI-XXXXXX

    Returns:
        Numeric portion or None if invalid

    Example:
        >>> parse_cci_id("CCI-000213")
        213
    """
    match = re.match(r"^CCI-(\d{6})$", cci_id)
    return int(match.group(1)) if match else None


def parse_rmf_control(control_id: str) -> Optional[Dict[str, Any]]:
    """
    Parse RMF control ID into components.

    Args:
        control_id: RMF control in format XX-N or XX-N (N)

    Returns:
        Dictionary with family and number

    Example:
        >>> parse_rmf_control("AC-1")
        {'family': 'AC', 'number': 1, 'enhancement': None}
        >>> parse_rmf_control("AC-2 (1)")
        {'family': 'AC', 'number': 2, 'enhancement': 1}
    """
    # Handle both AC-1 and AC-2 (1) formats
    match = re.match(r"^([A-Z]+)-(\d+)(?:\s*\((\d+)\))?$", control_id)
    if match:
        return {
            "family": match.group(1),
            "number": int(match.group(2)),
            "enhancement": int(match.group(3)) if match.group(3) else None,
        }
    return None


def get_severity_order(severity: str) -> int:
    """
    Get numeric order for severity levels (for sorting).

    Args:
        severity: Severity level (high/medium/low)

    Returns:
        Numeric order (0=high, 1=medium, 2=low)
    """
    severity_map = {"high": 0, "medium": 1, "low": 2}
    return severity_map.get(severity.lower(), 999)


@lru_cache(maxsize=128)
def get_control_family_name(family_code: str) -> str:
    """
    Get full name for RMF control family code.

    Uses lru_cache for performance (standard library functools).

    Args:
        family_code: Two-letter family code (e.g., 'AC')

    Returns:
        Full family name

    Example:
        >>> get_control_family_name('AC')
        'Access Control'
    """
    family_names = {
        "AC": "Access Control",
        "AT": "Awareness and Training",
        "AU": "Audit and Accountability",
        "CA": "Assessment, Authorization, and Monitoring",
        "CM": "Configuration Management",
        "CP": "Contingency Planning",
        "IA": "Identification and Authentication",
        "IR": "Incident Response",
        "MA": "Maintenance",
        "MP": "Media Protection",
        "PE": "Physical and Environmental Protection",
        "PL": "Planning",
        "PM": "Program Management",
        "PS": "Personnel Security",
        "PT": "Personally Identifiable Information Processing and Transparency",
        "RA": "Risk Assessment",
        "SA": "System and Services Acquisition",
        "SC": "System and Communications Protection",
        "SI": "System and Information Integrity",
        "SR": "Supply Chain Risk Management",
    }
    return family_names.get(family_code.upper(), f"Unknown Family ({family_code})")


def filter_by_severity(requirements: Dict[str, Any], severities: List[str]) -> Dict[str, Any]:
    """
    Filter requirements by severity level(s).

    Args:
        requirements: Dict of requirements with severity info
        severities: List of severity levels to include (high/medium/low)

    Returns:
        Filtered requirements
    """
    severities_lower = [s.lower() for s in severities]
    return {
        req_id: req_data
        for req_id, req_data in requirements.items()
        if isinstance(req_data, dict) and req_data.get("severity", "").lower() in severities_lower
    }


def group_by_severity(requirements: Dict[str, Any]) -> Dict[str, List[str]]:
    """
    Group requirement IDs by severity level.

    Args:
        requirements: Dict of requirements

    Returns:
        Dict with severity levels as keys, lists of V-IDs as values

    Example:
        >>> group_by_severity(requirements)
        {
            'high': ['V-214518', 'V-214519'],
            'medium': ['V-214520'],
            'low': ['V-214521']
        }
    """
    grouped = {"high": [], "medium": [], "low": []}

    for req_id, req_data in requirements.items():
        if isinstance(req_data, dict):
            severity = req_data.get("severity", "").lower()
            if severity in grouped:
                grouped[severity].append(req_id)

    return grouped
