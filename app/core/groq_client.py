"""Groq API client with retry logic and error handling."""

import base64
from io import BytesIO
from typing import Any

import httpx
from openai import AsyncOpenAI
from PIL import Image
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import get_settings
from app.core.exceptions import GeminiAPIException
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class GroqClient:
    """Client for interacting with Groq API (OpenAI-compatible)."""

    def __init__(self) -> None:
        """Initialize Groq client with configuration."""
        self.settings = get_settings()
        self.client: httpx.AsyncClient | None = None
        self.openai_client: AsyncOpenAI | None = None
        
        # Initialize OpenAI client if API key is provided
        if self.settings.openai_api_key:
            self.openai_client = AsyncOpenAI(api_key=self.settings.openai_api_key)

    async def __aenter__(self) -> "GroqClient":
        """Async context manager entry."""
        self.client = httpx.AsyncClient(
            timeout=self.settings.api_timeout,
            headers={"Authorization": f"Bearer {self.settings.groq_api_key}"}
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        if self.client:
            await self.client.aclose()

    async def _ensure_client(self) -> httpx.AsyncClient:
        """Ensure HTTP client is initialized."""
        if self.client is None:
            self.client = httpx.AsyncClient(
                timeout=self.settings.api_timeout,
                headers={"Authorization": f"Bearer {self.settings.groq_api_key}"}
            )
        return self.client

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.HTTPError),
    )
    async def generate_text(self, prompt: str) -> str:
        """Generate text using Groq API with retry logic.
        
        Args:
            prompt: Text prompt for generation
            
        Returns:
            Generated text
            
        Raises:
            GeminiAPIException: If API request fails
        """
        client = await self._ensure_client()
        url = f"{self.settings.groq_base_url}/chat/completions"
        
        payload = {
            "model": self.settings.groq_text_model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.9,
            "max_tokens": 4096,
            "top_p": 1,
        }

        try:
            logger.info(f"Generating text with prompt length: {len(prompt)}")
            response = await client.post(url, json=payload)
            response.raise_for_status()
            
            data = response.json()
            text = data["choices"][0]["message"]["content"]
            
            logger.info(f"Text generated successfully, length: {len(text)}")
            return text
            
        except httpx.HTTPStatusError as e:
            logger.error(f"Groq API HTTP error: {e.response.status_code}", exc_info=True)
            raise GeminiAPIException(
                f"Groq API request failed: {e.response.status_code}",
                details={"status_code": e.response.status_code, "response": e.response.text},
            )
        except (KeyError, IndexError) as e:
            logger.error("Invalid response format from Groq API", exc_info=True)
            raise GeminiAPIException(
                "Invalid response format from Groq API",
                details={"error": str(e)},
            )
        except httpx.RequestError as e:
            logger.error(f"Groq API request error: {str(e)}", exc_info=True)
            raise GeminiAPIException(
                f"Failed to connect to Groq API: {str(e)}",
                details={"error": str(e)},
            )

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((httpx.HTTPError, Exception)),
    )
    async def generate_image(self, prompt: str, image_data: bytes | None = None) -> bytes:
        """Generate image using DALL-E 3 or return placeholder.
        
        Args:
            prompt: Text prompt for image generation
            image_data: Optional input image data (not used for DALL-E)
            
        Returns:
            Generated image as bytes
            
        Raises:
            GeminiAPIException: If API request fails
        """
        # If OpenAI API key is configured, use DALL-E 3
        if self.openai_client:
            try:
                logger.info(f"Generating image with DALL-E 3: {prompt[:100]}...")
                
                # Create a more concise prompt for DALL-E (max 4000 chars)
                dalle_prompt = prompt[:1000] if len(prompt) > 1000 else prompt
                
                response = await self.openai_client.images.generate(
                    model=self.settings.dalle_model,
                    prompt=dalle_prompt,
                    size=self.settings.image_size,
                    quality="standard",
                    n=1,
                )
                
                image_url = response.data[0].url
                
                # Download the generated image
                async with httpx.AsyncClient() as client:
                    img_response = await client.get(image_url)
                    img_response.raise_for_status()
                    image_bytes = img_response.content
                
                logger.info(f"Image generated successfully, size: {len(image_bytes)} bytes")
                return image_bytes
                
            except Exception as e:
                logger.error(f"DALL-E image generation failed: {e}", exc_info=True)
                logger.warning("Falling back to placeholder image")
                # Fall through to placeholder
        
        # Fallback: Return a colored placeholder
        logger.warning("No OpenAI API key configured, using placeholder image")
        img = Image.new("RGB", (1024, 1024), (200, 220, 240))
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        return buffer.getvalue()

    async def close(self) -> None:
        """Close the HTTP client."""
        if self.client:
            await self.client.aclose()
            self.client = None


# Global client instance
_groq_client: GroqClient | None = None


async def get_groq_client() -> GroqClient:
    """Get or create the global Groq client instance."""
    global _groq_client
    if _groq_client is None:
        _groq_client = GroqClient()
        await _groq_client._ensure_client()
    return _groq_client


async def cleanup_groq_client() -> None:
    """Cleanup the global Groq client."""
    global _groq_client
    if _groq_client:
        await _groq_client.close()
        _groq_client = None


# Backward compatibility aliases
get_gemini_client = get_groq_client
cleanup_gemini_client = cleanup_groq_client
