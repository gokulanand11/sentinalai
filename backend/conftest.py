"""
Configuration for pytest testing framework.
"""
import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))


@pytest.fixture
def client():
    """Create test client."""
    from fastapi.testclient import TestClient
    from app.main import app
    
    return TestClient(app)


@pytest.fixture
def test_user_data():
    """Test user data."""
    return {
        "name": "Test User",
        "email": "test@example.com",
        "password": "testpass123",
        "role": "analyst"
    }


@pytest.fixture
def test_credentials():
    """Test login credentials."""
    return {
        "email": "test@example.com",
        "password": "testpass123"
    }
