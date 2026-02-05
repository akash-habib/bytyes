"""Story generation service."""

import json
from typing import Any

from app.core.exceptions import GeminiAPIException, ValidationException
from app.core.groq_client import get_groq_client
from app.core.logging_config import get_logger
from app.models.schemas import StoryPage
from app.prompts.story_prompt import build_story_prompt

logger = get_logger(__name__)


async def generate_story_template(age: int, direction: str) -> list[dict[str, Any]]:
    """Generate a story template using Gemini API.
    
    Args:
        age: Target age for the story
        direction: Story theme or direction
        
    Returns:
        List of story pages as dictionaries
        
    Raises:
        GeminiAPIException: If API request fails
        ValidationException: If generated content is invalid
    """
    logger.info(f"Generating story template for age {age}, theme: {direction}")
    
    try:
        client = await get_groq_client()
        prompt = build_story_prompt(age, direction)
        
        # Generate story content
        text_response = await client.generate_text(prompt)
        
        # Clean response (remove markdown code blocks if present)
        text_response = text_response.strip()
        if text_response.startswith("```json"):
            text_response = text_response[7:]
        if text_response.startswith("```"):
            text_response = text_response[3:]
        if text_response.endswith("```"):
            text_response = text_response[:-3]
        text_response = text_response.strip()
        
        # Parse JSON
        try:
            pages_data = json.loads(text_response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}", exc_info=True)
            raise ValidationException(
                "Failed to parse story content from AI",
                details={"error": str(e), "response_preview": text_response[:200]},
            )
        
        # Validate structure
        if not isinstance(pages_data, list):
            raise ValidationException("Story content must be a list of pages")
        
        if not (8 <= len(pages_data) <= 10):
            raise ValidationException(
                f"Story must have 8-10 pages, got {len(pages_data)}"
            )
        
        # Validate each page using Pydantic
        validated_pages = []
        for page_data in pages_data:
            try:
                page = StoryPage(**page_data)
                validated_pages.append(page.model_dump())
            except Exception as e:
                logger.error(f"Invalid page data: {e}", exc_info=True)
                raise ValidationException(
                    f"Invalid page structure: {str(e)}",
                    details={"page_data": page_data},
                )
        
        logger.info(f"Successfully generated story with {len(validated_pages)} pages")
        return validated_pages
        
    except (GeminiAPIException, ValidationException):
        raise
    except Exception as e:
        logger.error(f"Unexpected error generating story: {e}", exc_info=True)
        raise GeminiAPIException(
            f"Failed to generate story: {str(e)}",
            details={"error": str(e)},
        )


async def customize_story_text(pages: list[dict[str, Any]], child_name: str) -> list[dict[str, Any]]:
    """Customize story pages by replacing placeholder with child's name.
    
    Args:
        pages: Original story pages
        child_name: Child's name for personalization
        
    Returns:
        Customized story pages
    """
    logger.info(f"Customizing story for child: {child_name}")
    
    customized = []
    for page in pages:
        customized_page = page.copy()
        customized_page["text"] = page["text"].replace("{{CHILD_NAME}}", child_name)
        customized.append(customized_page)
    
    logger.info(f"Successfully customized {len(customized)} pages")
    return customized
