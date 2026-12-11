"""Pytest configuration for feature/E2E tests.

Feature tests validate complete workflows from end-to-end, testing how the UI
integrates with backend services. These inherit fixtures from tests/fixtures/conftest.py.
"""

import pytest

# Feature tests inherit all fixtures from tests/fixtures/conftest.py
# This file can be used for feature-test-specific configuration if needed

@pytest.fixture
def feature_setup():
    """Setup for feature/E2E tests - can be overridden in specific test classes."""
    # Pre-test setup
    yield
    # Post-test cleanup (nothing to clean up yet)
