"""Pydantic models for request/response validation."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator


class StoryPage(BaseModel):
    """Represents a single page in a story."""

    page_number: Annotated[int, Field(ge=1, le=20, description="Page number")]
    text: Annotated[str, Field(min_length=10, max_length=500, description="Page text")]
    illustration_prompt: Annotated[
        str, Field(min_length=10, max_length=1000, description="Image generation prompt")
    ]


class StoryTemplate(BaseModel):
    """Story template with multiple pages."""

    id: Annotated[str, Field(description="Unique template identifier")]
    age: Annotated[int, Field(ge=2, le=12, description="Target age")]
    direction: Annotated[str, Field(min_length=5, max_length=200, description="Story theme/direction")]
    pages: Annotated[list[StoryPage], Field(min_length=8, max_length=10, description="Story pages")]
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("pages")
    @classmethod
    def validate_page_numbers(cls, pages: list[StoryPage]) -> list[StoryPage]:
        """Ensure page numbers are sequential."""
        expected_pages = sorted(range(1, len(pages) + 1))
        actual_pages = sorted([p.page_number for p in pages])
        
        if actual_pages != expected_pages:
            raise ValueError(f"Page numbers must be sequential from 1 to {len(pages)}")
        
        return pages


class CreateStoryRequest(BaseModel):
    """Request model for creating a story template."""

    age: Annotated[int, Field(ge=2, le=12, description="Target age for the story")]
    direction: Annotated[
        str, 
        Field(
            min_length=5,
            max_length=200,
            description="Story theme or direction",
            examples=["Adventure in space", "Friendship and kindness"]
        )
    ]


class CustomizeStoryRequest(BaseModel):
    """Request model for customizing a story."""

    template_id: Annotated[str, Field(description="ID of the story template")]
    child_name: Annotated[
        str,
        Field(
            min_length=1,
            max_length=50,
            description="Child's name for personalization"
        )
    ]

    @field_validator("child_name")
    @classmethod
    def validate_child_name(cls, name: str) -> str:
        """Validate and clean child name."""
        name = name.strip()
        if not name:
            raise ValueError("Child name cannot be empty")
        # Basic sanitation - allow letters, spaces, hyphens, apostrophes
        if not all(c.isalpha() or c in " -'" for c in name):
            raise ValueError("Child name contains invalid characters")
        return name


class StoryResponse(BaseModel):
    """Response model for story creation/customization."""

    template_id: str = Field(description="Story template ID")
    pdf_url: str = Field(description="URL/path to generated PDF")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: Literal["success", "processing", "failed"] = Field(default="success")


class ErrorResponse(BaseModel):
    """Standard error response model."""

    error: str = Field(description="Error type")
    message: str = Field(description="Human-readable error message")
    details: dict = Field(default_factory=dict, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthCheckResponse(BaseModel):
    """Health check response model."""

    status: Literal["healthy", "unhealthy"] = Field(description="Service status")
    version: str = Field(description="Application version")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    checks: dict[str, bool] = Field(default_factory=dict, description="Individual health checks")
