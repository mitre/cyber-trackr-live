"""
High-level helper client for cyber.trackr.live API.

Provides convenience methods following the helper pattern documented in
docs/helper-pattern.md

Uses Python standard libraries for robust functionality:
- re: Pattern matching and ID parsing
- difflib: Fuzzy string matching
- functools: Caching with lru_cache
"""

from typing import Optional, Callable, Dict, Any, List
import time
import sys
from pathlib import Path

# Add generated client to path
sys.path.insert(0, str(Path(__file__).parent.parent / "cyber_trackr_client"))

# Import utilities
from .utilities import (
    normalize_search_term,
    fuzzy_match_score,
    parse_v_id,
    parse_sv_id,
    parse_srg_id,
    parse_cci_id,
    parse_rmf_control,
    get_severity_order,
    get_control_family_name,
    filter_by_severity,
    group_by_severity,
)

from cyber_trackr_api_client import Client
from cyber_trackr_api_client.api.documents import (
    list_all_documents,
    get_document,
    get_requirement,
)
from cyber_trackr_api_client.api.rmf_controls import (
    list_rmf_controls_v4,
    list_rmf_controls_v5,
    get_rmf_control_v4,
    get_rmf_control_v5,
)
from cyber_trackr_api_client.api.cci import (
    list_ccis,
    get_cci_details,
)
from cyber_trackr_api_client.api.scap import (
    list_scap_documents,
)


class CyberTrackrHelper:
    """
    High-level helper methods for cyber.trackr.live API.

    This class wraps the generated client and provides convenient methods
    for common operations like filtering STIGs/SRGs, batch fetching, and
    cross-referencing CCI/RMF data.

    Features:
    - Optional HTTP caching with hishel (RFC 9111 compliant)
    - Optional rate limiting to respect API limits
    - Smart search with fuzzy matching
    - Severity filtering and grouping
    - Cross-reference mapping (STIG → CCI → RMF)

    Example:
        >>> # Basic usage
        >>> helper = CyberTrackrHelper()
        >>> stigs = helper.list_stigs()

        >>> # With caching (recommended for production)
        >>> helper = CyberTrackrHelper(enable_cache=True, cache_ttl=3600)
        >>> stigs = helper.list_stigs()  # First call hits API
        >>> stigs = helper.list_stigs()  # Second call hits cache (fast!)

        >>> # With custom rate limiting
        >>> helper = CyberTrackrHelper(rate_limit_per_second=5)
    """

    def __init__(
        self,
        base_url: str = "https://cyber.trackr.live/api",
        enable_cache: bool = False,
        cache_dir: Optional[str] = None,
        cache_ttl: int = 3600,
        cache_backend: str = "filesystem",
        rate_limit_per_second: Optional[int] = None,
    ):
        """
        Initialize the helper client with optional optimizations.

        Args:
            base_url: Base URL for the API
            enable_cache: Enable HTTP caching (recommended: True)
            cache_dir: Cache directory path (default: ~/.cache/cyber_trackr_live)
            cache_ttl: Cache TTL in seconds (default: 1 hour)
            cache_backend: Storage backend ('filesystem', 'sqlite', 'redis')
            rate_limit_per_second: Max requests per second (None = no limit)

        Example:
            >>> # Production setup with caching
            >>> helper = CyberTrackrHelper(
            ...     enable_cache=True,
            ...     cache_ttl=7200,  # 2 hours
            ...     rate_limit_per_second=10
            ... )
        """
        if enable_cache:
            try:
                from .cache import create_cached_client

                # Use cached client with hishel
                self.client = create_cached_client(
                    base_url=base_url, cache_dir=cache_dir, ttl=cache_ttl, backend=cache_backend
                )
                self._cache_enabled = True
            except ImportError:
                # Fallback to regular client if hishel not installed
                self.client = Client(base_url=base_url)
                self._cache_enabled = False
                import warnings

                warnings.warn(
                    "hishel not installed. Install with: pip install hishel\n"
                    "Caching disabled, using regular client."
                )
        else:
            self.client = Client(base_url=base_url)
            self._cache_enabled = False

        self._rate_limit = rate_limit_per_second
        self._base_url = base_url

    # ===== Document Filtering Helpers =====

    def list_stigs(self) -> Dict[str, Any]:
        """
        List only STIGs (excludes SRGs).

        Returns:
            Dictionary of STIG names to version arrays
        """
        all_docs = list_all_documents.sync(client=self.client)
        return {
            name: versions
            for name, versions in all_docs.additional_properties.items()
            if not self.is_srg(name)
        }

    def list_srgs(self) -> Dict[str, Any]:
        """
        List only SRGs (excludes STIGs).

        Returns:
            Dictionary of SRG names to version arrays
        """
        all_docs = list_all_documents.sync(client=self.client)
        return {
            name: versions
            for name, versions in all_docs.additional_properties.items()
            if self.is_srg(name)
        }

    @staticmethod
    def is_srg(name: str) -> bool:
        """
        Check if a document name is an SRG.

        Logic matches Ruby implementation:
        - Contains 'Security_Requirements_Guide'
        - Contains '(SRG)'
        - Ends with 'SRG'

        Args:
            name: Document name to check

        Returns:
            True if SRG, False if STIG

        Example:
            >>> CyberTrackrHelper.is_srg("Application_Security_Requirements_Guide")
            True
            >>> CyberTrackrHelper.is_srg("Red_Hat_Enterprise_Linux_9_STIG")
            False
        """
        return "Security_Requirements_Guide" in name or "(SRG)" in name or name.endswith("SRG")

    def search_documents(self, keyword: str, doc_type: str = "all") -> Dict[str, Any]:
        """
        Search for documents by keyword with smart matching.

        Handles various formats intelligently:
        - "Red Hat" matches "Red_Hat"
        - "RedHat" matches "Red_Hat"
        - "red hat" matches "Red_Hat"
        - Case-insensitive matching

        Args:
            keyword: Search term (flexible format)
            doc_type: Filter by type - 'all', 'stig', or 'srg'

        Returns:
            Matching documents

        Raises:
            ValueError: If doc_type is not 'all', 'stig', or 'srg'

        Example:
            >>> helper.search_documents("Red Hat", doc_type='stig')
            >>> helper.search_documents("redhat", doc_type='stig')
            >>> helper.search_documents("Red_Hat", doc_type='stig')
            # All three return the same results
        """
        if doc_type not in ("all", "stig", "srg"):
            raise ValueError(f"doc_type must be 'all', 'stig', or 'srg', got: {doc_type}")

        all_docs = list_all_documents.sync(client=self.client)

        # Filter by type
        if doc_type == "stig":
            filtered = {
                name: v
                for name, v in all_docs.additional_properties.items()
                if not self.is_srg(name)
            }
        elif doc_type == "srg":
            filtered = {
                name: v for name, v in all_docs.additional_properties.items() if self.is_srg(name)
            }
        else:
            filtered = all_docs.additional_properties

        # Normalize keyword for flexible matching using utility function
        keyword_normalized = normalize_search_term(keyword)

        return {
            name: versions
            for name, versions in filtered.items()
            if keyword_normalized in normalize_search_term(name)
        }

    def get_latest_version(self, name: str) -> Optional[Dict]:
        """Get the latest version of a document."""
        all_docs = list_all_documents.sync(client=self.client)
        versions = all_docs.additional_properties.get(name)

        if not versions:
            return None

        # Sort by version and release
        return max(versions, key=lambda v: (int(v.version), float(v.release)))

    # ===== Batch Fetching Helpers =====

    def fetch_complete_stig(
        self,
        name: str,
        version: str,
        release: str,
        delay: float = 0.1,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> Dict[str, Any]:
        """
        Fetch complete STIG with all requirement details.

        This method fetches the base document and then retrieves detailed
        information for each requirement (not just summaries).

        Args:
            name: STIG name
            version: Version number
            release: Release number
            delay: Delay between API calls in seconds (default: 0.1)
            progress_callback: Optional callback called as (current, total, vuln_id)

        Returns:
            Complete STIG document with detailed requirements

        Example:
            >>> def progress(current, total, vuln_id):
            ...     print(f"Fetching {current}/{total}: {vuln_id}")
            >>> helper = CyberTrackrHelper()
            >>> stig = helper.fetch_complete_stig(
            ...     "Red_Hat_Enterprise_Linux_9_STIG", "1", "2",
            ...     progress_callback=progress
            ... )
        """
        # Get base document
        doc = get_document.sync(name=name, version=version, release=release, client=self.client)
        doc_dict = doc.to_dict()

        if not doc_dict.get("requirements"):
            return doc_dict

        total = len(doc_dict["requirements"])

        # Fetch detailed data for each requirement
        for index, vuln_id in enumerate(doc_dict["requirements"].keys()):
            if progress_callback:
                progress_callback(index + 1, total, vuln_id)

            try:
                detailed = get_requirement.sync(
                    name=name, version=version, release=release, vuln=vuln_id, client=self.client
                )
                doc_dict["requirements"][vuln_id] = detailed.to_dict()

                # Rate limiting
                if delay > 0 and index < total - 1:
                    time.sleep(delay)
            except Exception as e:
                print(f"Warning: Failed to fetch {vuln_id}: {e}", file=sys.stderr)

        return doc_dict

    # ===== RMF Control Helpers =====

    def get_control_family(self, family_code: str, revision: int = 5) -> Dict[str, Any]:
        """
        Get all controls for a specific family.

        Args:
            family_code: RMF family code (e.g., 'AC', 'AU', 'CM')
            revision: RMF revision (4 or 5, default: 5)

        Returns:
            Controls in the family
        """
        if revision == 4:
            all_controls = list_rmf_controls_v4.sync(client=self.client)
        else:
            all_controls = list_rmf_controls_v5.sync(client=self.client)

        family_upper = family_code.upper()
        # RmfControlList has a 'controls' property with additional_properties
        controls_dict = all_controls.controls.additional_properties
        return {
            control_id: title
            for control_id, title in controls_dict.items()
            if control_id.startswith(f"{family_upper}-")
        }

    def compare_control_revisions(self, control_id: str) -> Dict[str, Any]:
        """
        Compare a control between Rev 4 and Rev 5.

        Args:
            control_id: RMF control ID (e.g., 'AC-1')

        Returns:
            Comparison of rev 4 vs rev 5
        """
        try:
            rev4 = get_rmf_control_v4.sync(control=control_id, client=self.client)
            rev5 = get_rmf_control_v5.sync(control=control_id, client=self.client)

            return {"control_id": control_id, "rev4": rev4.to_dict(), "rev5": rev5.to_dict()}
        except Exception as e:
            return {"control_id": control_id, "error": str(e)}

    def get_control_with_ccis(self, control_id: str, revision: int = 5) -> Dict[str, Any]:
        """
        Get control with all mapped CCIs.

        Args:
            control_id: RMF control ID (e.g., 'AC-1')
            revision: RMF revision (4 or 5, default: 5)

        Returns:
            Control details with CCIs
        """
        if revision == 4:
            control = get_rmf_control_v4.sync(control=control_id, client=self.client)
        else:
            control = get_rmf_control_v5.sync(control=control_id, client=self.client)

        ccis = self.get_ccis_for_rmf_control(control_id, revision)

        return {"control": control.to_dict(), "ccis": ccis}

    # ===== CCI Helpers =====

    def search_ccis(self, keyword: str) -> Dict[str, str]:
        """
        Search CCI definitions by keyword.

        Args:
            keyword: Search term

        Returns:
            Matching CCIs with definitions
        """
        all_ccis = list_ccis.sync(client=self.client)
        keyword_lower = keyword.lower()

        return {
            cci_id: definition
            for cci_id, definition in all_ccis.additional_properties.items()
            if keyword_lower in definition.lower()
        }

    def get_ccis_for_rmf_control(self, control_id: str, revision: int = 5) -> List[str]:
        """
        Get CCIs for a specific RMF control.

        Args:
            control_id: RMF control ID (e.g., "AC-1")
            revision: RMF revision (4 or 5)

        Returns:
            List of CCI IDs that map to this control
        """
        all_ccis = list_ccis.sync(client=self.client)
        matching_ccis = []

        for cci_id in all_ccis.additional_properties.keys():
            try:
                detailed = get_cci_details.sync(item=cci_id, client=self.client)
                detailed_dict = detailed.to_dict()

                # Check if this CCI maps to our control
                if detailed_dict.get("assessment_procedures"):
                    for ap in detailed_dict["assessment_procedures"]:
                        if ap.get(
                            "control_identifier", ""
                        ).upper() == control_id.upper() and f"R{revision}" in ap.get(
                            "nist_control_family", ""
                        ):
                            matching_ccis.append(cci_id)
                            break
            except Exception as e:
                print(f"Error fetching CCI {cci_id}: {e}", file=sys.stderr)

        return matching_ccis

    def get_ccis_for_stig_requirement(
        self, name: str, version: str, release: str, vuln_id: str
    ) -> List[str]:
        """
        Get CCIs associated with a STIG requirement.

        Args:
            name: STIG name
            version: Version number
            release: Release number
            vuln_id: V-ID (e.g., 'V-214518')

        Returns:
            List of CCI IDs
        """
        requirement = get_requirement.sync(
            name=name, version=version, release=release, vuln=vuln_id, client=self.client
        )
        req_dict = requirement.to_dict()

        # Extract CCIs from requirement
        ccis = req_dict.get("cci_control", [])
        if isinstance(ccis, str):
            ccis = [ccis]

        return [cci for cci in ccis if cci]

    def get_cci_with_controls(self, cci_id: str) -> Dict[str, Any]:
        """
        Get detailed CCI with mapped RMF controls.

        Args:
            cci_id: CCI ID (e.g., 'CCI-000001')

        Returns:
            CCI details with RMF mappings
        """
        cci = get_cci_details.sync(item=cci_id, client=self.client)
        cci_dict = cci.to_dict()

        # Extract control identifiers from assessment procedures
        controls = {}
        if cci_dict.get("assessment_procedures"):
            for ap in cci_dict["assessment_procedures"]:
                control_id = ap.get("control_identifier")
                family = ap.get("nist_control_family", "")

                if control_id and family:
                    revision = 5 if "R5" in family.upper() else 4
                    if control_id not in controls:
                        controls[control_id] = {"revisions": []}
                    controls[control_id]["revisions"].append(revision)

        return {"cci": cci_dict, "mapped_controls": controls}

    # ===== SCAP Helpers =====

    def list_scap_for_stig(self, stig_name: str) -> Dict[str, Any]:
        """
        List SCAP documents for a specific STIG.

        Args:
            stig_name: STIG name to search for

        Returns:
            Matching SCAP documents
        """
        all_scap = list_scap_documents.sync(client=self.client)

        return {
            name: versions
            for name, versions in all_scap.additional_properties.items()
            if stig_name in name
        }

    def get_latest_scap_for_stig(self, stig_name: str) -> Optional[Dict]:
        """
        Get latest SCAP document for a given STIG.

        Args:
            stig_name: STIG name

        Returns:
            Latest SCAP document info or None
        """
        scap_docs = self.list_scap_for_stig(stig_name)
        if not scap_docs:
            return None

        # Get first match and find its latest version
        scap_name = list(scap_docs.keys())[0]
        return self.get_latest_version(scap_name)

    # ===== Cross-Reference Helpers =====

    def map_stig_to_rmf(
        self, name: str, version: str, release: str, delay: float = 0.1
    ) -> Dict[str, Dict]:
        """
        Map STIG requirements to RMF controls via CCIs.

        Args:
            name: STIG name
            version: Version number
            release: Release number
            delay: Delay between API calls

        Returns:
            Mapping of V-IDs to RMF controls
        """
        doc = get_document.sync(name=name, version=version, release=release, client=self.client)
        doc_dict = doc.to_dict()
        mapping = {}

        for vuln_id in doc_dict.get("requirements", {}).keys():
            try:
                # Get CCIs for this requirement
                ccis = self.get_ccis_for_stig_requirement(name, version, release, vuln_id)

                # For each CCI, get mapped controls
                controls = []
                for cci_id in ccis:
                    cci_details = self.get_cci_with_controls(cci_id)
                    controls.extend(cci_details["mapped_controls"].keys())

                mapping[vuln_id] = {"ccis": ccis, "rmf_controls": list(set(controls))}

                if delay > 0:
                    time.sleep(delay)

            except Exception as e:
                print(f"Error mapping {vuln_id}: {e}", file=sys.stderr)
                mapping[vuln_id] = {"error": str(e)}

        return mapping

    def get_compliance_chain(
        self, name: str, version: str, release: str, vuln_id: str
    ) -> Dict[str, Any]:
        """
        Get the full compliance chain for a requirement.

        Args:
            name: STIG name
            version: Version number
            release: Release number
            vuln_id: V-ID (e.g., 'V-214518')

        Returns:
            Complete chain: STIG req → CCI → RMF control
        """
        requirement = get_requirement.sync(
            name=name, version=version, release=release, vuln=vuln_id, client=self.client
        )
        req_dict = requirement.to_dict()
        ccis = self.get_ccis_for_stig_requirement(name, version, release, vuln_id)

        chain = {
            "stig_requirement": {
                "v_id": vuln_id,
                "title": req_dict.get("rule_title"),
                "severity": req_dict.get("severity"),
            },
            "ccis": [],
            "rmf_controls": [],
        }

        for cci_id in ccis:
            cci_info = self.get_cci_with_controls(cci_id)
            chain["ccis"].append({"id": cci_id, "definition": cci_info["cci"].get("definition")})
            chain["rmf_controls"].extend(cci_info["mapped_controls"].keys())

        chain["rmf_controls"] = list(set(chain["rmf_controls"]))
        return chain

    # ===== Additional Smart Helper Methods =====

    def get_requirements_by_severity(
        self, name: str, version: str, release: str, severities: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Get requirements filtered by severity level(s).

        Args:
            name: Document name
            version: Version number
            release: Release number
            severities: List of severities to include (default: ['high'])

        Returns:
            Filtered requirements grouped by severity

        Example:
            >>> helper.get_requirements_by_severity(
            ...     "Red_Hat_Enterprise_Linux_9", "1", "2",
            ...     severities=['high', 'medium']
            ... )
        """
        if severities is None:
            severities = ["high"]

        doc = get_document.sync(name=name, version=version, release=release, client=self.client)
        doc_dict = doc.to_dict()
        requirements = doc_dict.get("requirements", {})

        return filter_by_severity(requirements, severities)

    def get_high_severity_requirements(
        self, name: str, version: str, release: str
    ) -> Dict[str, Any]:
        """
        Convenience method to get only HIGH severity requirements.

        Args:
            name: Document name
            version: Version number
            release: Release number

        Returns:
            High severity requirements only
        """
        return self.get_requirements_by_severity(name, version, release, severities=["high"])

    def get_requirements_summary_by_severity(
        self, name: str, version: str, release: str
    ) -> Dict[str, List[str]]:
        """
        Get summary of requirements grouped by severity.

        Args:
            name: Document name
            version: Version number
            release: Release number

        Returns:
            Dict with severity levels and lists of V-IDs

        Example:
            >>> summary = helper.get_requirements_summary_by_severity(
            ...     "Red_Hat_Enterprise_Linux_9", "1", "2"
            ... )
            >>> print(f"High: {len(summary['high'])}")
            >>> print(f"Medium: {len(summary['medium'])}")
            >>> print(f"Low: {len(summary['low'])}")
        """
        doc = get_document.sync(name=name, version=version, release=release, client=self.client)
        doc_dict = doc.to_dict()
        requirements = doc_dict.get("requirements", {})

        return group_by_severity(requirements)

    def parse_requirement_id(self, req_id: str) -> Optional[Dict[str, Any]]:
        """
        Parse any requirement ID format (V-ID or SV-ID).

        Uses utilities module for parsing.

        Args:
            req_id: Requirement ID (V-XXXXXX or SV-XXXXXXrXXXXXX_rule)

        Returns:
            Parsed ID components or None

        Example:
            >>> helper.parse_requirement_id("V-214518")
            {'type': 'v_id', 'number': 214518}
            >>> helper.parse_requirement_id("SV-214518r997541_rule")
            {'type': 'sv_id', 'number': 214518, 'revision': 997541, ...}
        """
        # Try V-ID first
        v_num = parse_v_id(req_id)
        if v_num is not None:
            return {"type": "v_id", "number": v_num}

        # Try SV-ID
        sv_parsed = parse_sv_id(req_id)
        if sv_parsed:
            return {"type": "sv_id", **sv_parsed}

        return None

    def get_control_family_info(self, family_code: str, revision: int = 5) -> Dict[str, Any]:
        """
        Get comprehensive information about a control family.

        Args:
            family_code: Two-letter family code (e.g., 'AC')
            revision: RMF revision (4 or 5)

        Returns:
            Family information with full name and controls

        Example:
            >>> info = helper.get_control_family_info('AC')
            >>> print(info['family_name'])  # "Access Control"
            >>> print(len(info['controls']))  # 25
        """
        controls = self.get_control_family(family_code, revision)

        return {
            "family_code": family_code.upper(),
            "family_name": get_control_family_name(family_code),
            "revision": revision,
            "control_count": len(controls),
            "controls": controls,
        }

    def fuzzy_search_documents(
        self, search_term: str, doc_type: str = "all", threshold: float = 0.6
    ) -> List[tuple]:
        """
        Search documents with fuzzy matching and scoring.

        Uses difflib for similarity matching. Returns results sorted by score.

        Args:
            search_term: Search term
            doc_type: Filter by type - 'all', 'stig', or 'srg'
            threshold: Minimum similarity score (0.0 to 1.0)

        Returns:
            List of (name, score, versions) tuples sorted by score (highest first)

        Example:
            >>> results = helper.fuzzy_search_documents("RedHat Linux")
            >>> for name, score, versions in results[:3]:
            ...     print(f"{score:.2f}: {name}")
            0.95: Red_Hat_Enterprise_Linux_9
            0.93: Red_Hat_Enterprise_Linux_8
            0.90: Red_Hat_Enterprise_Linux_7
        """
        all_docs = list_all_documents.sync(client=self.client)

        # Filter by type
        if doc_type == "stig":
            filtered = {
                name: v
                for name, v in all_docs.additional_properties.items()
                if not self.is_srg(name)
            }
        elif doc_type == "srg":
            filtered = {
                name: v for name, v in all_docs.additional_properties.items() if self.is_srg(name)
            }
        else:
            filtered = all_docs.additional_properties

        # Calculate fuzzy scores
        results = []
        for name, versions in filtered.items():
            score = fuzzy_match_score(search_term, name)
            if score >= threshold:
                results.append((name, score, versions))

        # Sort by score (highest first)
        results.sort(key=lambda x: x[1], reverse=True)

        return results
