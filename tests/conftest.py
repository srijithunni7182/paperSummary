import pytest
import os
from unittest.mock import patch, MagicMock

@pytest.fixture
def mock_env():
    """Mock environment variables for testing."""
    with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key-123"}):
        yield

@pytest.fixture
def mock_env_no_key():
    """Mock environment with no API key."""
    with patch.dict(os.environ, {}, clear=True):
        yield
