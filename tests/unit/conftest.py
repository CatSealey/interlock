"""Pytest configuration specific to unit tests."""

import pytest

# Unit tests inherit all fixtures from tests/fixtures/conftest.py
# This file can be used for unit-test-specific configuration if needed

@pytest.mark.usefixtures("cleanup_mocks")
class BaseTestCase:
    """Base class for all unit tests - ensures consistent setup/teardown."""
    pass
