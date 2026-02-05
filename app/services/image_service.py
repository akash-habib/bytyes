"""Image generation and processing service."""

import asyncio
from io import BytesIO
from typing import Any

from PIL import Image

from app.core.exceptions import FileProcessingException, GeminiAPIException
from app.core.groq_client import get_groq_client
from app.core.logging_config import get_logger
from app.prompts.story_prompt import build_character_prompt, build_illustration_prompt

logger = get_logger(__name__)


async def generate_character_image(photo_bytes: bytes | None = None) -> bytes:
    """Generate a character image based on photo (or create a generic one).
    
    Args:
        photo_bytes: Optional photo bytes for character generation
        
    Returns:
        Generated character image as bytes
        
    Raises:
        GeminiAPIException: If image generation fails
        FileProcessingException: If image processing fails
    """
    logger.info("Generating character image")
    
    try:
        client = await get_groq_client()
        prompt = build_character_prompt()
        
        # Note: Groq vision analyzes images but doesn't generate them
        # Using placeholder images for now
        # In production, integrate with DALL-E, Stability AI, or Replicate
        
        logger.warning("Groq doesn't generate images, using placeholder")
        
        # Create a placeholder
        return _create_placeholder_image(400, 400, (100, 150, 255))
            
    except Exception as e:
        logger.error(f"Character image generation failed: {e}", exc_info=True)
        raise FileProcessingException(
            f"Failed to generate character image: {str(e)}",
            details={"error": str(e)},
        )


async def generate_page_images(pages: list[dict[str, Any]]) -> list[bytes]:
    """Generate illustration images for all story pages concurrently.
    
    Args:
        pages: List of story page dictionaries with illustration_prompt
        
    Returns:
        List of image bytes for each page
        
    Raises:
        GeminiAPIException: If image generation fails
    """
    logger.info(f"Generating images for {len(pages)} pages")
    
    try:
        client = await get_groq_client()
        
        # Create tasks for concurrent generation
        tasks = []
        for idx, page in enumerate(pages):
            prompt = build_illustration_prompt(page["illustration_prompt"])
            task = _generate_single_image(client, prompt, idx + 1)
            tasks.append(task)
        
        # Generate all images concurrently
        images = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check for errors
        valid_images = []
        for idx, result in enumerate(images):
            if isinstance(result, Exception):
                logger.error(f"Page {idx + 1} image generation failed: {result}")
                # Use placeholder for failed images
                valid_images.append(_create_placeholder_image(800, 600, (200, 200, 220)))
            else:
                valid_images.append(result)
        
        logger.info(f"Successfully generated {len(valid_images)} page images")
        return valid_images
        
    except Exception as e:
        logger.error(f"Unexpected error generating page images: {e}", exc_info=True)
        raise GeminiAPIException(
            f"Failed to generate page images: {str(e)}",
            details={"error": str(e)},
        )


async def _generate_single_image(client, prompt: str, page_num: int) -> bytes:
    """Generate a single image with error handling.
    
    Args:
        client: Gemini client instance
        prompt: Image generation prompt
        page_num: Page number for logging
        
    Returns:
        Generated image bytes
    """
    try:
        logger.debug(f"Generating image for page {page_num}")
        image_bytes = await client.generate_image(prompt)
        logger.debug(f"Page {page_num} image generated, size: {len(image_bytes)} bytes")
        return image_bytes
    except Exception as e:
        logger.warning(f"Page {page_num} image generation failed, using placeholder: {e}")
        return _create_placeholder_image(800, 600, (200, 200, 220))


def _create_placeholder_image(width: int, height: int, color: tuple[int, int, int]) -> bytes:
    """Create a placeholder image.
    
    Args:
        width: Image width
        height: Image height
        color: RGB color tuple
        
    Returns:
        Image as bytes
    """
    img = Image.new("RGB", (width, height), color)
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


async def process_uploaded_photo(photo_bytes: bytes, max_size: tuple[int, int] = (1024, 1024)) -> bytes:
    """Process and resize uploaded photo.
    
    Args:
        photo_bytes: Original photo bytes
        max_size: Maximum dimensions (width, height)
        
    Returns:
        Processed photo bytes
        
    Raises:
        FileProcessingException: If processing fails
    """
    try:
        logger.info("Processing uploaded photo")
        
        # Open and validate image
        img = Image.open(BytesIO(photo_bytes))
        
        # Convert to RGB if necessary
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        
        # Resize if too large
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Save to bytes
        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=85, optimize=True)
        processed_bytes = buffer.getvalue()
        
        logger.info(f"Photo processed, size: {len(processed_bytes)} bytes")
        return processed_bytes
        
    except Exception as e:
        logger.error(f"Photo processing failed: {e}", exc_info=True)
        raise FileProcessingException(
            f"Failed to process photo: {str(e)}",
            details={"error": str(e)},
        )
