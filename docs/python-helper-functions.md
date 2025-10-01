# Python Helper Functions Design

Comprehensive helper functions for the cyber.trackr.live API Python client.

## Organization

Helpers are organized into focused modules:

```
cyber_trackr_helper/
├── __init__.py
├── client.py           # Main helper client (STIGs/SRGs)
├── cci.py             # CCI-specific helpers
├── rmf.py             # RMF control helpers
├── scap.py            # SCAP helpers
├── cross_reference.py # Cross-referencing between domains
└── utilities.py       # ID parsing and utilities
```

---

## 1. Document Helpers (client.py)

Already implemented - see existing code.

---

## 2. CCI Helpers (cci.py)

### Core CCI Operations

```python
def list_all_ccis() -> Dict[str, str]:
    """
    List all CCIs with their definitions.

    Returns:
        Dict mapping CCI-ID to definition text

    Example:
        >>> ccis = list_all_ccis()
        >>> print(ccis['CCI-000001'])
        "The organization develops an access control policy..."
    """

def get_cci(cci_id: str) -> Dict:
    """
    Get complete CCI details including RMF mappings.

    Args:
        cci_id: CCI identifier (e.g., 'CCI-000001')

    Returns:
        Complete CCI details with assessment procedures
    """

def search_ccis(keyword: str, case_sensitive: bool = False) -> Dict[str, str]:
    """
    Search CCI definitions by keyword.

    Args:
        keyword: Search term
        case_sensitive: Whether search is case-sensitive (default: False)

    Returns:
        Matching CCIs with definitions

    Example:
        >>> ccis = search_ccis("password")
        >>> print(f"Found {len(ccis)} CCIs about passwords")
    """
```

### CCI-to-RMF Mapping

```python
def get_ccis_for_control(control_id: str, revision: int = 5) -> List[str]:
    """
    Get all CCIs that map to a specific RMF control.

    Args:
        control_id: RMF control (e.g., 'AC-1')
        revision: RMF revision (4 or 5)

    Returns:
        List of CCI IDs that map to this control

    Example:
        >>> ccis = get_ccis_for_control('AC-1', revision=5)
        >>> print(f"AC-1 has {len(ccis)} CCIs")
    """

def get_cci_control_mapping(cci_id: str) -> Dict:
    """
    Get RMF control mapping for a CCI.

    Returns:
        Dict with rev 4 and rev 5 control mappings

    Example:
        >>> mapping = get_cci_control_mapping('CCI-000001')
        >>> print(mapping['rev5']['control'])  # 'AC-1'
    """
```

### CCI Analysis

```python
def group_ccis_by_control(revision: int = 5) -> Dict[str, List[str]]:
    """
    Group all CCIs by their RMF control.

    Args:
        revision: RMF revision (4 or 5)

    Returns:
        Dict mapping control_id -> [cci_ids]

    Example:
        >>> grouped = group_ccis_by_control(revision=5)
        >>> print(f"AC-2 has {len(grouped['AC-2'])} CCIs")
    """

def get_cci_statistics() -> Dict:
    """
    Get statistics about CCI distribution.

    Returns:
        Stats including total CCIs, CCIs per control family, etc.
    """
```

---

## 3. RMF Control Helpers (rmf.py)

### Core RMF Operations

```python
def list_controls(revision: int = 5) -> Dict[str, str]:
    """
    List all RMF controls with titles.

    Args:
        revision: RMF revision (4 or 5)

    Returns:
        Dict mapping control_id -> title
    """

def get_control(control_id: str, revision: int = 5) -> Dict:
    """
    Get complete control details including CCIs.

    Args:
        control_id: Control identifier (e.g., 'AC-1')
        revision: RMF revision (4 or 5)

    Returns:
        Complete control details with CCI mappings
    """

def get_control_family(family: str, revision: int = 5) -> Dict[str, Dict]:
    """
    Get all controls in a control family.

    Args:
        family: Family code (AC, AU, CM, etc.)
        revision: RMF revision (4 or 5)

    Returns:
        Dict of controls in the family

    Example:
        >>> ac_controls = get_control_family('AC', revision=5)
        >>> print(f"Access Control has {len(ac_controls)} controls")
    """

def list_control_families(revision: int = 5) -> List[str]:
    """
    List all control family codes.

    Returns:
        List of family codes (AC, AU, CM, etc.)
    """
```

### RMF Comparison

```python
def compare_control_revisions(control_id: str) -> Dict:
    """
    Compare a control between Rev 4 and Rev 5.

    Args:
        control_id: Control identifier (e.g., 'AC-1')

    Returns:
        Dict with rev4 and rev5 details, plus changes summary

    Example:
        >>> comparison = compare_control_revisions('AC-1')
        >>> print(comparison['changes'])
    """

def find_new_controls_in_rev5() -> List[str]:
    """
    Find controls that exist in Rev 5 but not Rev 4.

    Returns:
        List of new control IDs
    """

def find_removed_controls_in_rev5() -> List[str]:
    """
    Find controls that existed in Rev 4 but removed in Rev 5.

    Returns:
        List of removed control IDs
    """
```

---

## 4. SCAP Helpers (scap.py)

### SCAP Operations

```python
def list_scap_documents() -> Dict:
    """
    List all SCAP documents.

    Returns:
        Dict of SCAP document names to versions
    """

def find_scap_for_stig(stig_name: str) -> List[Dict]:
    """
    Find SCAP documents related to a STIG.

    Args:
        stig_name: STIG name to search for

    Returns:
        List of matching SCAP documents with version info

    Example:
        >>> scaps = find_scap_for_stig("Windows_10")
        >>> for scap in scaps:
        ...     print(scap['name'])
    """

def get_scap_document(title: str, version: str, release: str) -> Dict:
    """
    Get complete SCAP document.

    Similar structure to STIG documents.
    """
```

---

## 5. Cross-Reference Helpers (cross_reference.py)

### STIG → CCI → RMF Chain

```python
def get_compliance_chain(
    stig_name: str,
    version: str,
    release: str,
    v_id: str,
    rmf_revision: int = 5
) -> Dict:
    """
    Get complete compliance chain for a STIG requirement.

    Chain: STIG requirement → CCIs → RMF controls

    Args:
        stig_name: STIG name
        version: Version number
        release: Release number
        v_id: Vulnerability ID (e.g., 'V-214518')
        rmf_revision: RMF revision (4 or 5)

    Returns:
        Dict containing:
        - requirement: Full requirement details
        - ccis: List of mapped CCIs with definitions
        - controls: List of RMF controls with details

    Example:
        >>> chain = get_compliance_chain(
        ...     "Red_Hat_Enterprise_Linux_9_STIG", "1", "2",
        ...     "V-257777", rmf_revision=5
        ... )
        >>> print(f"Maps to {len(chain['controls'])} RMF controls")
    """

def map_stig_to_rmf(
    stig_name: str,
    version: str,
    release: str,
    rmf_revision: int = 5
) -> Dict[str, List[str]]:
    """
    Map all STIG requirements to RMF controls.

    Args:
        stig_name: STIG name
        version: Version number
        release: Release number
        rmf_revision: RMF revision (4 or 5)

    Returns:
        Dict mapping requirement V-IDs to list of RMF control IDs

    Example:
        >>> mapping = map_stig_to_rmf(
        ...     "Red_Hat_Enterprise_Linux_9_STIG", "1", "2"
        ... )
        >>> print(f"V-257777 maps to: {mapping['V-257777']}")
    """

def get_control_coverage_for_stig(
    stig_name: str,
    version: str,
    release: str,
    rmf_revision: int = 5
) -> Dict:
    """
    Analyze which RMF controls are covered by a STIG.

    Returns:
        Dict with:
        - covered_controls: List of control IDs covered
        - coverage_map: Control -> list of V-IDs
        - statistics: Coverage stats

    Example:
        >>> coverage = get_control_coverage_for_stig(
        ...     "Red_Hat_Enterprise_Linux_9_STIG", "1", "2"
        ... )
        >>> print(f"Covers {len(coverage['covered_controls'])} controls")
    """
```

### RMF → CCI → STIG Chain

```python
def get_stigs_for_control(
    control_id: str,
    rmf_revision: int = 5
) -> Dict[str, List[str]]:
    """
    Find all STIGs that implement a specific RMF control.

    Args:
        control_id: RMF control (e.g., 'AC-1')
        rmf_revision: RMF revision (4 or 5)

    Returns:
        Dict mapping STIG names to lists of V-IDs

    Example:
        >>> stigs = get_stigs_for_control('AC-2', revision=5)
        >>> for stig_name in stigs:
        ...     print(f"{stig_name}: {len(stigs[stig_name])} requirements")
    """
```

### Gap Analysis

```python
def find_missing_cci_mappings(
    stig_name: str,
    version: str,
    release: str
) -> List[str]:
    """
    Find STIG requirements without CCI mappings.

    Returns:
        List of V-IDs that lack CCI mappings
    """

def compare_stig_coverage(
    stig1_name: str,
    stig1_version: str,
    stig1_release: str,
    stig2_name: str,
    stig2_version: str,
    stig2_release: str,
    rmf_revision: int = 5
) -> Dict:
    """
    Compare RMF control coverage between two STIGs.

    Returns:
        Dict with:
        - common_controls: Controls covered by both
        - stig1_only: Controls only in STIG 1
        - stig2_only: Controls only in STIG 2
    """
```

---

## 6. Utility Helpers (utilities.py)

### ID Parsing

```python
def parse_v_id(v_id: str) -> Dict:
    """
    Parse V-ID into components.

    Args:
        v_id: V-ID string (e.g., 'V-214518')

    Returns:
        Dict with 'prefix' and 'number'

    Example:
        >>> parse_v_id('V-214518')
        {'prefix': 'V', 'number': 214518}
    """

def parse_sv_id(sv_id: str) -> Dict:
    """
    Parse SV-ID into components.

    Args:
        sv_id: SV-ID string (e.g., 'SV-214518r997541_rule')

    Returns:
        Dict with 'number', 'revision', 'type'

    Example:
        >>> parse_sv_id('SV-214518r997541_rule')
        {'number': 214518, 'revision': 997541, 'type': 'rule'}
    """

def parse_srg_id(srg_id: str) -> Dict:
    """
    Parse SRG-ID into components.

    Args:
        srg_id: SRG-ID string (e.g., 'SRG-NET-000015-ALG-000016')

    Returns:
        Dict with category, number, subcategory, subnumber

    Example:
        >>> parse_srg_id('SRG-NET-000015-ALG-000016')
        {
            'category': 'NET',
            'number': 15,
            'subcategory': 'ALG',
            'subnumber': 16
        }
    """

def parse_cci_id(cci_id: str) -> Dict:
    """
    Parse CCI-ID into components.

    Args:
        cci_id: CCI-ID string (e.g., 'CCI-000213')

    Returns:
        Dict with 'prefix' and 'number'
    """

def parse_control_id(control_id: str) -> Dict:
    """
    Parse RMF control ID into components.

    Args:
        control_id: Control ID (e.g., 'AC-2', 'AC-2(1)', 'AC-2(1)(a)')

    Returns:
        Dict with family, number, enhancement, subenhancement

    Example:
        >>> parse_control_id('AC-2(1)(a)')
        {
            'family': 'AC',
            'number': 2,
            'enhancement': 1,
            'subenhancement': 'a'
        }
    """
```

### Validation

```python
def validate_v_id(v_id: str) -> bool:
    """Validate V-ID format (V-XXXXXX)"""

def validate_cci_id(cci_id: str) -> bool:
    """Validate CCI-ID format (CCI-XXXXXX)"""

def validate_control_id(control_id: str) -> bool:
    """Validate RMF control ID format"""
```

### Batch Operations

```python
def batch_fetch_with_retry(
    fetch_func: Callable,
    items: List[Any],
    delay: float = 0.1,
    max_retries: int = 3,
    progress_callback: Optional[Callable] = None
) -> List[Any]:
    """
    Batch fetch with retry logic and rate limiting.

    Generic helper for batching API calls with error handling.
    """
```

---

## Implementation Priority

### Phase 1 (Immediate - for your task):
1. CCI helpers (list, get, search)
2. RMF helpers (list, get, get_family)
3. Basic cross-reference (compliance_chain)

### Phase 2 (Near-term):
1. SCAP helpers
2. Advanced cross-reference (mapping, coverage)
3. Utility functions

### Phase 3 (Future):
1. Gap analysis
2. Comparison functions
3. Statistics and analytics

Would you like me to implement Phase 1 helpers now so you can use them for your task?
