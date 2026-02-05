"""Test configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Test client fixture."""
    return TestClient(app)


@pytest.fixture
def sample_story_data():
    """Sample story data for testing."""
    return {
        "age": 5,
        "direction": "Adventure in space",
    }


@pytest.fixture
def sample_pages():
    """Sample story pages for testing."""
    return [
        {
            "page_number": 1,
            "text": "{{CHILD_NAME}} was a brave explorer.",
            "illustration_prompt": "A child in a spaceship",
        },
        {
            "page_number": 2,
            "text": "{{CHILD_NAME}} discovered a new planet.",
            "illustration_prompt": "A colorful alien planet",
        },
    ]
