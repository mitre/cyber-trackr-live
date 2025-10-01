"""
Pytest configuration for cyber_trackr_client tests.

This file contains shared fixtures and configuration for all tests.
"""

import pytest


@pytest.fixture
def api_base_url():
    """Return the base URL for the API."""
    return "https://cyber.trackr.live/api"


@pytest.fixture
def mock_configuration(api_base_url):
    """Return a mock Configuration object for testing."""
    try:
        from cyber_trackr_client import Configuration

        config = Configuration()
        config.host = api_base_url
        return config
    except ImportError:
        pytest.skip("Client not yet generated")


@pytest.fixture
def api_client(mock_configuration):
    """Return an ApiClient instance for testing."""
    try:
        from cyber_trackr_client import ApiClient

        return ApiClient(mock_configuration)
    except ImportError:
        pytest.skip("Client not yet generated")
