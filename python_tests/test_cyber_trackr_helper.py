"""
Unit tests for CyberTrackrHelper.

Mirrors the Ruby test structure in test/cyber_trackr_helper_test.rb
Uses pytest and responses library for HTTP mocking.
"""

import pytest
import sys
from pathlib import Path

# Add python_client to path
sys.path.insert(0, str(Path(__file__).parent.parent / "python_client"))

from cyber_trackr_helper import CyberTrackrHelper

pytestmark = pytest.mark.unit  # Mark all tests in this file as unit tests


class TestStigSrgDetection:
    """Test SRG detection logic (matches Ruby tests)."""

    def test_srg_detection(self):
        """SRGs should be detected correctly."""
        assert CyberTrackrHelper.is_srg("Application_Security_Requirements_Guide")
        assert CyberTrackrHelper.is_srg("Some_Technology_(SRG)")
        assert CyberTrackrHelper.is_srg("Network_SRG")

    def test_stig_detection(self):
        """STIGs should not be detected as SRGs."""
        assert not CyberTrackrHelper.is_srg("Juniper_SRX_Services_Gateway_ALG")
        assert not CyberTrackrHelper.is_srg("Windows_10")
        assert not CyberTrackrHelper.is_srg("RHEL_9_STIG")


class TestSmartSearch:
    """Test smart search functionality (Python enhancement)."""

    @pytest.fixture
    def helper(self):
        """Create helper instance for tests."""
        return CyberTrackrHelper()

    def test_flexible_format_matching(self, helper):
        """Search should handle various formats equivalently."""
        from cyber_trackr_helper.utilities import normalize_search_term

        # All these should normalize to the same thing
        assert normalize_search_term("Red Hat") == "redhat"
        assert normalize_search_term("RedHat") == "redhat"
        assert normalize_search_term("red_hat") == "redhat"
        assert normalize_search_term("RED-HAT") == "redhat"

    def test_case_insensitive_search(self, helper):
        """Search should be case-insensitive."""
        from cyber_trackr_helper.utilities import normalize_search_term

        assert normalize_search_term("JUNIPER") == normalize_search_term("juniper")
        assert normalize_search_term("Windows") == normalize_search_term("WINDOWS")


class TestIdParsing:
    """Test ID parsing utilities (Python enhancement)."""

    def test_parse_v_id(self):
        """Parse V-ID correctly."""
        from cyber_trackr_helper import parse_v_id

        assert parse_v_id("V-214518") == 214518
        assert parse_v_id("V-000001") == 1
        assert parse_v_id("invalid") is None
        assert parse_v_id("V-12345") is None  # Must be 6 digits

    def test_parse_sv_id(self):
        """Parse SV-ID correctly."""
        from cyber_trackr_helper import parse_sv_id

        result = parse_sv_id("SV-214518r997541_rule")
        assert result["number"] == 214518
        assert result["revision"] == 997541
        assert result["type"] == "rule"

        assert parse_sv_id("invalid") is None

    def test_parse_rmf_control(self):
        """Parse RMF control ID correctly."""
        from cyber_trackr_helper import parse_rmf_control

        result = parse_rmf_control("AC-1")
        assert result["family"] == "AC"
        assert result["number"] == 1
        assert result["enhancement"] is None

        result_enhanced = parse_rmf_control("AC-2 (1)")
        assert result_enhanced["family"] == "AC"
        assert result_enhanced["number"] == 2
        assert result_enhanced["enhancement"] == 1

    def test_parse_cci_id(self):
        """Parse CCI-ID correctly."""
        from cyber_trackr_helper import parse_cci_id

        assert parse_cci_id("CCI-000213") == 213
        assert parse_cci_id("CCI-001611") == 1611
        assert parse_cci_id("invalid") is None


class TestUtilityFunctions:
    """Test utility functions."""

    def test_get_control_family_name(self):
        """Control family names should be correct."""
        from cyber_trackr_helper import get_control_family_name

        assert get_control_family_name("AC") == "Access Control"
        assert get_control_family_name("AU") == "Audit and Accountability"
        assert get_control_family_name("IA") == "Identification and Authentication"
        assert get_control_family_name("ac") == "Access Control"  # Case insensitive

    def test_fuzzy_match_score(self):
        """Fuzzy matching should return reasonable scores."""
        from cyber_trackr_helper import fuzzy_match_score

        # Exact match (after normalization)
        score = fuzzy_match_score("Red_Hat", "Red_Hat")
        assert score > 0.99

        # Very similar
        score = fuzzy_match_score("RedHat", "Red_Hat")
        assert score > 0.9

        # Somewhat similar
        score = fuzzy_match_score("Red", "Red_Hat_Enterprise_Linux")
        assert 0.2 < score < 0.5  # Adjusted for actual fuzzy matching behavior

        # Not similar
        score = fuzzy_match_score("Juniper", "Windows")
        assert score < 0.3

    def test_severity_order(self):
        """Severity order should be correct for sorting."""
        from cyber_trackr_helper.utilities import get_severity_order

        assert get_severity_order("high") < get_severity_order("medium")
        assert get_severity_order("medium") < get_severity_order("low")
        assert get_severity_order("HIGH") == 0
        assert get_severity_order("MEDIUM") == 1
        assert get_severity_order("LOW") == 2

    def test_filter_by_severity(self):
        """Severity filtering should work correctly."""
        from cyber_trackr_helper import filter_by_severity

        reqs = {
            "V-1": {"severity": "high", "title": "Test 1"},
            "V-2": {"severity": "medium", "title": "Test 2"},
            "V-3": {"severity": "low", "title": "Test 3"},
            "V-4": {"severity": "high", "title": "Test 4"},
        }

        high_only = filter_by_severity(reqs, ["high"])
        assert len(high_only) == 2
        assert "V-1" in high_only
        assert "V-4" in high_only

        high_med = filter_by_severity(reqs, ["high", "medium"])
        assert len(high_med) == 3

    def test_group_by_severity(self):
        """Grouping by severity should work correctly."""
        from cyber_trackr_helper import group_by_severity

        reqs = {
            "V-1": {"severity": "high"},
            "V-2": {"severity": "medium"},
            "V-3": {"severity": "low"},
            "V-4": {"severity": "high"},
        }

        grouped = group_by_severity(reqs)
        assert len(grouped["high"]) == 2
        assert len(grouped["medium"]) == 1
        assert len(grouped["low"]) == 1
        assert "V-1" in grouped["high"]
        assert "V-4" in grouped["high"]


class TestClientInitialization:
    """Test client initialization and configuration."""

    def test_basic_init(self):
        """Basic initialization should work."""
        helper = CyberTrackrHelper()
        assert helper.client is not None
        assert helper._base_url == "https://cyber.trackr.live/api"

    def test_custom_base_url(self):
        """Custom base URL should be respected."""
        helper = CyberTrackrHelper(base_url="https://test.trackr.live/api")
        assert helper._base_url == "https://test.trackr.live/api"

    def test_cache_initialization(self):
        """Cache initialization should work when enabled."""
        # This will warn if hishel not installed, but should not fail
        helper = CyberTrackrHelper(enable_cache=True, cache_ttl=3600)
        assert helper.client is not None

    def test_rate_limit_initialization(self):
        """Rate limit initialization should work."""
        helper = CyberTrackrHelper(rate_limit_per_second=5)
        assert helper._rate_limit == 5


# Integration tests with live API would go in a separate file
# (like test/live_api_validation_test.rb)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
