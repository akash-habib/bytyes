"""Tests for story service."""

import pytest

from app.services.story_service import customize_story_text


@pytest.mark.asyncio
async def test_customize_story_text(sample_pages):
    """Test story text customization."""
    child_name = "Emma"
    customized = await customize_story_text(sample_pages, child_name)
    
    assert len(customized) == len(sample_pages)
    assert "Emma" in customized[0]["text"]
    assert "{{CHILD_NAME}}" not in customized[0]["text"]


@pytest.mark.asyncio
async def test_customize_preserves_structure(sample_pages):
    """Test that customization preserves page structure."""
    customized = await customize_story_text(sample_pages, "Test")
    
    for original, custom in zip(sample_pages, customized):
        assert original["page_number"] == custom["page_number"]
        assert original["illustration_prompt"] == custom["illustration_prompt"]
