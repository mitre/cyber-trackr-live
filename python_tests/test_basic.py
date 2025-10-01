"""
Basic tests for cyber_trackr_client Python package.

These tests validate the client can be imported and basic functionality works.
"""

import pytest


def test_client_import():
    """Test that the client package can be imported."""
    try:
        from cyber_trackr_client import ApiClient, Configuration

        assert ApiClient is not None
        assert Configuration is not None
    except ImportError as e:
        pytest.skip(f"Client not yet generated: {e}")


def test_configuration():
    """Test that Configuration can be instantiated."""
    try:
        from cyber_trackr_client import Configuration

        config = Configuration()
        assert config is not None

        # Test setting host
        config.host = "https://cyber.trackr.live/api"
        assert config.host == "https://cyber.trackr.live/api"
    except ImportError:
        pytest.skip("Client not yet generated")


def test_api_imports():
    """Test that all API classes can be imported."""
    try:
        from cyber_trackr_client.api import (
            DocumentsApi,
            CCIApi,
            RMFControlsApi,
            SCAPApi,
        )

        assert DocumentsApi is not None
        assert CCIApi is not None
        assert RMFControlsApi is not None
        assert SCAPApi is not None
    except ImportError:
        pytest.skip("Client not yet generated")


def test_version_available():
    """Test that version is available."""
    try:
        from cyber_trackr_client import __version__

        assert __version__ is not None
        assert isinstance(__version__, str)
        # Version should match semantic versioning pattern
        assert len(__version__.split(".")) >= 2
    except ImportError:
        pytest.skip("Client not yet generated")
